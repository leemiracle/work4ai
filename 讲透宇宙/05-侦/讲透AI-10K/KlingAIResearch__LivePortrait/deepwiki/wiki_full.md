# Page: LivePortrait Project Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-08-05.md](assets/docs/changelog/2024-08-05.md)
- [assets/docs/changelog/2024-08-06.md](assets/docs/changelog/2024-08-06.md)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [requirements.txt](requirements.txt)
- [requirements_base.txt](requirements_base.txt)
- [requirements_macOS.txt](requirements_macOS.txt)

</details>



This document details the steps required to install and set up the LivePortrait environment. It covers prerequisites, platform-specific instructions, and the process for downloading necessary model weights. For an overview of the LivePortrait project, refer to [1]().

## 1. System Requirements

Before proceeding with the installation, ensure your system meets the following requirements:

*   **Operating System**: Linux, Windows, or macOS (Apple Silicon).
*   **Python**: Version 3.10.
*   **Package Manager**: `conda` (Anaconda or Miniconda).
*   **Version Control**: `git`.
*   **Video Processing**: `FFmpeg`.

### 1.1. Installing Prerequisites

1.  **Git**: Follow the instructions on the [official Git website](https://git-scm.com/) to install `git`.
2.  **Conda**: Download and install [Anaconda](https://www.anaconda.com/products/distribution) or [Miniconda](https://docs.conda.io/en/latest/miniconda.html).
3.  **FFmpeg**: Refer to the detailed guide on [assets/docs/how-to-install-ffmpeg.md]() for `FFmpeg` installation instructions.

Sources: [readme.md:81-82]()

## 2. Environment Setup

### 2.1. Clone the Repository

First, clone the LivePortrait repository and navigate into its directory:

```bash
git clone https://github.com/KlingTeam/LivePortrait
cd LivePortrait
```

Sources: [readme.md:84-85]()

### 2.2. Create and Activate Conda Environment

Create a new `conda` environment named `LivePortrait` with Python 3.10 and activate it:

```bash
conda create -n LivePortrait python=3.10
conda activate LivePortrait
```

Sources: [readme.md:88-90]()

### 2.3. Install Dependencies

The installation process for dependencies varies slightly depending on your operating system and whether you intend to use the Animals mode.

#### 2.3.1. For Linux and Windows Users

For Linux and Windows users, the `X-Pose` dependency is required for the Animals mode. This dependency relies on a CUDA-compatible PyTorch installation.

1.  **Check CUDA Version**: Determine your installed CUDA version using `nvcc -V`.
    ```bash
    nvcc -V # example versions: 11.1, 11.8, 12.1, etc.
    ```
    Sources: [readme.md:99-101]()

2.  **Install PyTorch**: Install the `torch`, `torchvision`, and `torchaudio` packages corresponding to your CUDA version. Refer to the [PyTorch Official Website](https://pytorch.org/get-started/previous-versions) for specific commands if your version is not listed.
    *   **Example for CUDA 11.8**:
        ```bash
        pip install torch==2.3.0 torchvision==0.18.0 torchaudio==2.3.0 --index-url https://download.pytorch.org/whl/cu118
        ```
    *   **Example for CUDA 12.1**:
        ```bash
        pip install torch==2.3.0 torchvision==0.18.0 torchaudio==2.3.0 --index-url https://download.pytorch.org/whl/cu121
        ```
    *   **Note on Windows CUDA versions**: Higher CUDA versions (e.g., 12.4, 12.6) on Windows may cause issues. Downgrading to CUDA 11.8 is recommended for stability. A downgrade guide is available [here](https://github.com/dimitribarbot/sd-webui-live-portrait/blob/main/assets/docs/how-to-install-xpose.md#cuda-toolkit-118).
    Sources: [readme.md:104-115]()

3.  **Install Remaining Dependencies**: Install the rest of the required packages using `pip`.
    ```bash
    pip install -r requirements.txt
    ```
    Sources: [readme.md:120-121]()

#### 2.3.2. For macOS with Apple Silicon Users

The `X-Pose` dependency, which is necessary for Animals mode, does not support macOS. Therefore, Animals mode is not available on macOS. Humans mode will function as usual.

Install dependencies using the macOS-specific requirements file:

```bash
pip install -r requirements_macOS.txt
```

Sources: [readme.md:127-128]()

## 3. Download Pretrained Weights

Pretrained model weights are essential for LivePortrait to function. They can be downloaded from HuggingFace or alternative sources.

### 3.1. Download from HuggingFace

The recommended method is to use the `huggingface-cli` tool. If you don't have it, install it first:

```bash
pip install -U "huggingface_hub[cli]"
```

Then, download the weights:

```bash
huggingface-cli download KlingTeam/LivePortrait --local-dir pretrained_weights --exclude "*.git*" "README.md" "docs"
```

Sources: [readme.md:133-137]()

### 3.2. Download from HuggingFace Mirror (if direct access is an issue)

If you encounter issues accessing HuggingFace directly, you can use `hf-mirror`:

```bash
export HF_ENDPOINT=https://hf-mirror.com
huggingface-cli download KlingTeam/LivePortrait --local-dir pretrained_weights --exclude "*.git*" "README.md" "docs"
```

Sources: [readme.md:142-144]()

### 3.3. Alternative Download Sources

Alternatively, you can download all pretrained weights from [Google Drive](https://drive.google.com/drive/folders/1UtKgzKjFAOmZkhNK-OYT0caJ_w2XAnib) or [Baidu Yun](https://pan.baidu.com/s/1MGctWmNla_vZxDbEp2Dtzw?pwd=z5cn). After downloading, unzip the files and place them in the `./pretrained_weights` directory.

Ensure the directory structure matches or contains the content described in [assets/docs/directory-structure.md]().

Sources: [readme.md:147-148]()

## 4. X-Pose Compilation (for Animals Mode on Linux/Windows)

If you plan to use the Animals mode on Linux or Windows with an NVIDIA GPU, you must compile the `MultiScaleDeformableAttention` operator used by `X-Pose`. This step is not required for Humans mode or macOS users.

```bash
cd src/utils/dependencies/XPose/models/UniPose/ops
python setup.py build install
cd - # returns to the LivePortrait root directory
```

Sources: [readme.md:186-188]()

## 5. Installation Flow Summary

The following diagram illustrates the overall installation and setup process:

```mermaid
graph TD
    A["User System"] --> B["Install Prerequisites (Git, Conda, FFmpeg)"];
    B --> C["Clone LivePortrait Repository"];
    C --> D["Create & Activate Conda Environment"];
    D --> E{"Operating System & Mode"};

    E -- "Linux/Windows (Humans Mode)" --> F["Install PyTorch (CUDA-compatible)"];
    E -- "Linux/Windows (Animals Mode)" --> F;
    E -- "macOS (Apple Silicon)" --> G["Install PyTorch (macOS-specific)"];

    F --> H["Install requirements.txt"];
    G --> I["Install requirements_macOS.txt"];

    H --> J["Download Pretrained Weights"];
    I --> J;

    J --> K{"Animals Mode on Linux/Windows?"};
    K -- "Yes" --> L["Compile X-Pose MultiScaleDeformableAttention"];
    K -- "No" --> M["Setup Complete"];

    L --> M;

    style A fill:#e0f2f1
    style B fill:#c8e6c9
    style C fill:#c8e6c9
    style D fill:#c8e6c9
    style E fill:#fff3cd
    style F fill:#e1f5ff
    style G fill:#e1f5ff
    style H fill:#e1f5ff
    style I fill:#e1f5ff
    style J fill:#c8e6c9
    style K fill:#fff3cd
    style L fill:#e1f5ff
    style M fill:#a5d6a7
```

Sources: [readme.md:79-149]()

## 6. Windows One-Click Installer

For Windows users, a one-click installer is available, simplifying the setup process. This installer supports both Humans and Animals modes.

1.  **Download the Installer**:
    *   From HuggingFace:
        ```bash
        huggingface-cli download cleardusk/LivePortrait-Windows LivePortrait-Windows-v20240829.zip --local-dir ./
        ```
    *   From HuggingFace Mirror:
        ```bash
        export HF_ENDPOINT=https://hf-mirror.com
        huggingface-cli download cleardusk/LivePortrait-Windows LivePortrait-Windows-v20240829.zip --local-dir ./
        ```
    *   Manually from the [HuggingFace page](https://huggingface.co/cleardusk/LivePortrait-Windows/blob/main/LivePortrait-Windows-v20240829.zip).

2.  **Run the Installer**: Unzip the downloaded package (`LivePortrait-Windows-v20240829.zip`).
    *   For Humans mode, double-click `run_windows_human.bat`.
    *   For Animals mode, double-click `run_windows_animal.bat`.

Sources: [readme.md:58](), [assets/docs/changelog/2024-08-05.md:1-19]()

---

# Page: Core Concepts and Terminology

# Core Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document defines key concepts and terminology used within the LivePortrait system. Understanding these terms is crucial for comprehending the system's architecture, functionality, and configuration. For details on the overall system architecture, refer to [1](). For specific installation instructions, see [1.1]().

## 1. Source and Driving Inputs

The LivePortrait system operates by animating a static portrait image or video (the "source") using the motion extracted from another video or motion template (the "driving" input).

### 1.1. Source Input
The **Source Input** is the image or video that will be animated.
*   **Source Image**: A static image of a human or animal portrait. The system will animate this image to mimic the motion from the driving input.
*   **Source Video**: A video of a human portrait. The system can perform video-to-video editing, applying motion from the driving input to the source video.

### 1.2. Driving Input
The **Driving Input** provides the motion information used to animate the source.
*   **Driving Video**: A video containing the desired facial and head movements. The system extracts keypoints and motion from this video to apply to the source.
*   **Motion Template (.pkl)**: A pre-extracted motion sequence saved as a `.pkl` file. These templates are generated from driving videos and contain only motion data, offering privacy protection and faster inference by avoiding repeated keypoint extraction. [readme.md:215-220]()

## 2. Core Animation Features

LivePortrait offers several features to control and enhance the animation process.

### 2.1. Stitching
**Stitching** refers to the process of seamlessly blending the animated face back into the original background of the source image or video. This ensures that only the face region is animated, while the rest of the image remains static, creating a natural-looking result.
*   Controlled by the `flag_stitching` argument [src/config/argument_config.py:29]().
*   It is recommended to enable stitching (`flag_stitching=True`) when head movement is small. It should be disabled (`flag_stitching=False`) if head movement is large or the source is an animal [src/config/argument_config.py:29-30]().

### 2.2. Retargeting Control
**Retargeting Control** allows for fine-grained adjustment of specific facial features, such as eye-open ratio and lip-open ratio, during animation. This enables transferring the expression characteristics from the driving input to the source.
*   **Eye Retargeting**: Transfers the eye-open ratio from the driving input to the source. Controlled by `flag_eye_retargeting` [src/config/argument_config.py:27]().
*   **Lip Retargeting**: Transfers the lip-open ratio from the driving input to the source. Controlled by `flag_lip_retargeting` [src/config/argument_config.py:28]().
*   **Normalize Lip**: An option to set the lip to a closed state before animation, effective only when eye and lip retargeting are disabled [src/config/argument_config.py:25]().

### 2.3. Relative Motion
**Relative Motion** is a technique where the motion extracted from the driving video is applied relative to the initial pose and expression of the source image. This helps maintain the identity and characteristics of the source while adopting the driving motion.
*   Controlled by `flag_relative_motion` [src/config/argument_config.py:31]().

### 2.4. Driving Options
The system provides different **Driving Options** to control how motion is applied, primarily affecting head movement and expression.
*   **Expression-friendly**: Adapts the driving motion with a global multiplier, suitable for human images to reduce head wobbling. This is the default option [src/config/argument_config.py:33-34]().
*   **Pose-friendly**: Focuses more on transferring the head pose from the driving video. This option is similar to previous versions of the system.
*   **Driving Multiplier**: A scalar (`driving_multiplier`) used with the "expression-friendly" option to adjust the intensity of the driving motion [src/config/argument_config.py:35]().

## 3. Processing and Optimization

### 3.1. Cropping
**Cropping** involves detecting the face in the source image/video and driving video, then extracting a region of interest for processing. This ensures that the animation focuses on the relevant facial area.
*   **Source Cropping**: Cropping the source portrait or video to a standardized "face-cropping space" [src/config/argument_config.py:32]().
*   **Driving Video Auto-cropping**: Automatically crops the driving video by tracking facial landmarks and calculating a 1:1 aspect ratio cropping box. This is recommended for user-provided driving videos [readme.md:201-211]().
*   **Paste-back**: After animation, the cropped and animated face is pasted back onto the original image's background [src/config/argument_config.py:31]().

### 3.2. Half-Precision Inference (FP16)
**Half-Precision Inference** utilizes FP16 (16-bit floating-point) arithmetic for model computations instead of the standard FP32 (32-bit floating-point). This can significantly speed up inference and reduce memory usage on compatible GPUs.
*   Controlled by `flag_use_half_precision` [src/config/argument_config.py:21]().
*   If visual artifacts (e.g., black boxes) appear, it may indicate GPU incompatibility, and this flag should be set to `False` [src/config/argument_config.py:21-22]().

### 3.3. `torch.compile`
`torch.compile` is a PyTorch feature that optimizes models for faster execution by compiling them into highly optimized kernels. When enabled, the first inference pass will involve an optimization process, making subsequent inferences faster.
*   Controlled by `flag_do_torch_compile` [src/config/argument_config.py:54]().
*   This feature is not supported on Windows and macOS [readme.md:252]().

## 4. System Components

### 4.1. `LivePortraitPipeline`
The `LivePortraitPipeline` (and `LivePortraitPipelineAnimal`) is the orchestrator of the animation process. It manages the flow from input processing to final output generation, coordinating various sub-components like the `LivePortraitWrapper` and `Cropper`.

### 4.2. `LivePortraitWrapper`
The `LivePortraitWrapper` (and `LivePortraitWrapperAnimal`) is responsible for loading and managing the core neural network models. It handles tasks such as feature extraction, keypoint transformation, and image generation.

### 4.3. `Cropper`
The `Cropper` module handles face detection, landmark extraction, and image/video cropping for both human and animal subjects. It prepares the visual inputs for the core animation pipeline.

### 4.4. `ArgumentConfig`
The `ArgumentConfig` dataclass [src/config/argument_config.py]() serves as the central repository for all command-line and Gradio UI parameters. It consolidates user inputs and system settings into a single, structured object.

### 4.5. `InferenceConfig`
The `InferenceConfig` dataclass holds parameters specifically related to model checkpoints, runtime flags (e.g., half-precision, `torch.compile`), and animation control parameters. It is derived from `ArgumentConfig`.

### 4.6. `CropConfig`
The `CropConfig` dataclass contains parameters for controlling face detection thresholds, scaling, and positional adjustments during cropping operations. It is also derived from `ArgumentConfig`.

## 5. Human vs. Animal Modes

The LivePortrait system supports both human and animal portrait animation, with distinct models and feature sets.

### 5.1. Human Mode
*   **Entry Points**: `inference.py` (CLI) and `app.py` (Gradio UI).
*   **Core Components**: `LivePortraitPipeline` and `LivePortraitWrapper`.
*   **Models**: Human-specific neural network models.
*   **Cropping**: `Cropper` uses human face detection.
*   **Features**: Supports the full feature set, including stitching, retargeting, and detailed pose/expression control.
*   **Platforms**: Linux, Windows, macOS.
*   **Hardware**: NVIDIA GPU, Apple Silicon, CPU.

### 5.2. Animal Mode
*   **Entry Points**: `inference_animals.py` (CLI) and `app_animals.py` (Gradio UI).
*   **Core Components**: `LivePortraitPipelineAnimal` and `LivePortraitWrapperAnimal`.
*   **Models**: Animal-specific neural network models, fine-tuned on animal data (e.g., cats and dogs) [assets/docs/changelog/2024-08-02.md:19]().
*   **Cropping**: `Cropper` uses animal face detection via the X-Pose framework [assets/docs/changelog/2024-08-02.md:24]().
*   **Features**: Currently has limited features; stitching and retargeting modules are not trained for animal models and are recommended to be disabled [assets/docs/changelog/2024-08-02.md:21-22]().
*   **Platforms**: Primarily tested on Linux and Windows with NVIDIA GPU; macOS is not supported due to X-Pose dependency [readme.md:181-182]().

## Diagram: Core Concepts Relationship

```mermaid
graph TD
    subgraph "User Inputs"
        SourceInput[Source Image/Video]
        DrivingInput[Driving Video/Motion Template (.pkl)]
    end

    subgraph "Configuration"
        ArgumentConfig(ArgumentConfig)
        InferenceConfig(InferenceConfig)
        CropConfig(CropConfig)
    end

    subgraph "Core System Components"
        Cropper(Cropper)
        LPWrapper(LivePortraitWrapper / LivePortraitWrapperAnimal)
        LPPipeline(LivePortraitPipeline / LivePortraitPipelineAnimal)
    end

    subgraph "Key Features"
        Stitching[Stitching]
        Retargeting[Retargeting Control<br/>(Eye, Lip)]
        RelativeMotion[Relative Motion]
        DrivingOptions[Driving Options<br/>(Expression-friendly, Pose-friendly)]
        HalfPrecision[Half-Precision Inference (FP16)]
        TorchCompile[torch.compile]
    end

    SourceInput --> Cropper
    DrivingInput --> Cropper
    DrivingInput --> MotionTemplate[Motion Template Generation]

    ArgumentConfig --> InferenceConfig
    ArgumentConfig --> CropConfig

    Cropper --> LPPipeline
    LPWrapper --> LPPipeline

    InferenceConfig --> LPWrapper
    CropConfig --> Cropper

    LPPipeline --> Stitching
    LPPipeline --> Retargeting
    LPPipeline --> RelativeMotion
    LPPipeline --> DrivingOptions
    LPPipeline --> HalfPrecision
    LPPipeline --> TorchCompile

    MotionTemplate --> DrivingInput

    style SourceInput fill:#e0f2f1
    style DrivingInput fill:#e0f2f1
    style MotionTemplate fill:#e0f2f1
    style ArgumentConfig fill:#f0f4c3
    style InferenceConfig fill:#f0f4c3
    style CropConfig fill:#f0f4c3
    style Cropper fill:#e1f5ff
    style LPWrapper fill:#fff3cd
    style LPPipeline fill:#c8e6c9
    style Stitching fill:#d1c4e9
    style Retargeting fill:#d1c4e9
    style RelativeMotion fill:#d1c4e9
    style DrivingOptions fill:#d1c4e9
    style HalfPrecision fill:#d1c4e9
    style TorchCompile fill:#d1c4e9
```
Sources:
* [readme.md]()
* [src/config/argument_config.py]()
* [assets/docs/changelog/2024-08-02.md]()
* [assets/docs/changelog/2024-07-10.md]()
* [src/utils/video.py]()

## Diagram: Human vs. Animal Mode Comparison

```mermaid
graph TD
    subgraph "LivePortrait System"
        HumanMode[Human Mode]
        AnimalMode[Animal Mode]
    end

    subgraph "Human Mode Details"
        H_Entry[inference.py / app.py]
        H_Pipeline[LivePortraitPipeline]
        H_Wrapper[LivePortraitWrapper]
        H_Models[Human-specific Models]
        H_Cropper[Cropper (Human Face Detection)]
        H_Features[Full Feature Set<br/>(Stitching, Retargeting, Pose/Exp Control)]
        H_Platforms[Linux, Windows, macOS]
        H_Hardware[NVIDIA GPU, Apple Silicon, CPU]
    end

    subgraph "Animal Mode Details"
        A_Entry[inference_animals.py / app_animals.py]
        A_Pipeline[LivePortraitPipelineAnimal]
        A_Wrapper[LivePortraitWrapperAnimal]
        A_Models[Animal-specific Models]
        A_Cropper[Cropper (Animal Face Detection via X-Pose)]
        A_Features[Limited Features<br/>(No Stitching/Retargeting)]
        A_Platforms[Linux, Windows (NVIDIA GPU)]
        A_Hardware[NVIDIA GPU]
    end

    HumanMode --> H_Entry
    HumanMode --> H_Pipeline
    HumanMode --> H_Wrapper
    HumanMode --> H_Models
    HumanMode --> H_Cropper
    HumanMode --> H_Features
    HumanMode --> H_Platforms
    HumanMode --> H_Hardware

    AnimalMode --> A_Entry
    AnimalMode --> A_Pipeline
    AnimalMode --> A_Wrapper
    AnimalMode --> A_Models
    AnimalMode --> A_Cropper
    AnimalMode --> A_Features
    AnimalMode --> A_Platforms
    AnimalMode --> A_Hardware

    style HumanMode fill:#c8e6c9
    style AnimalMode fill:#ffe0b2
    style H_Entry fill:#e0f2f1
    style H_Pipeline fill:#e0f2f1
    style H_Wrapper fill:#e0f2f1
    style H_Models fill:#e0f2f1
    style H_Cropper fill:#e0f2f1
    style H_Features fill:#e0f2f1
    style H_Platforms fill:#e0f2f1
    style H_Hardware fill:#e0f2f1
    style A_Entry fill:#fff3cd
    style A_Pipeline fill:#fff3cd
    style A_Wrapper fill:#fff3cd
    style A_Models fill:#fff3cd
    style A_Cropper fill:#fff3cd
    style A_Features fill:#fff3cd
    style A_Platforms fill:#fff3cd
    style A_Hardware fill:#fff3cd
```
Sources:
* [readme.md]()
* [assets/docs/changelog/2024-08-02.md]()

---

# Page: Command-Line Interfaces (CLI)

# Command-Line Interfaces (CLI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app_animals.py](app_animals.py)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference.py](inference.py)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/check_windows_port.py](src/utils/check_windows_port.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the command-line interfaces (CLIs) provided by the LivePortrait project for animating human and animal portraits. It covers the usage, arguments, and specific functionalities of the `inference.py` and `inference_animals.py` scripts. For information on the graphical user interfaces, see [3](3). For details on the underlying configuration system, refer to [5](5).

## 2.1 Human Portrait Animation CLI

The `inference.py` script provides the command-line interface for animating human portraits. It allows users to specify source images or videos and driving videos or motion templates to generate animated outputs.

### Usage

To run the human portrait animation CLI, execute the `inference.py` script with Python:

```bash
python inference.py [OPTIONS]
```

### Core Arguments

The `inference.py` script utilizes arguments defined in the `ArgumentConfig` dataclass [src/config/argument_config.py:14-51](). These arguments control input/output paths, inference parameters, and cropping options.

| Argument | Alias | Type | Default Value | Description |
| :------- | :---- | :--- | :------------ | :---------- |
| `--source` | `-s` | `str` | `assets/examples/source/s0.jpg` | Path to the source portrait (image or video). |
| `--driving` | `-d` | `str` | `assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `--output_dir` | `-o` | `str` | `animations/` | Directory to save the generated output video. |
| `--flag_use_half_precision` | | `bool` | `True` | Whether to use half-precision (FP16) for inference. Set to `False` if black boxes appear due to GPU incompatibility. |
| `--flag_crop_driving_video` | | `bool` | `False` | Whether to automatically crop the driving video. |
| `--device_id` | | `int` | `0` | GPU device ID to use. |
| `--flag_force_cpu` | | `bool` | `False` | Force CPU inference (Work In Progress). |
| `--flag_stitching` | | `bool` | `True` | Whether to enable stitching. Recommended `True` for small head movements, `False` for large movements or animal sources. |
| `--flag_relative_motion` | | `bool` | `True` | Whether to use relative motion. |
| `--flag_pasteback` | | `bool` | `True` | Whether to paste the animated face back to the original image space. |
| `--flag_do_crop` | | `bool` | `True` | Whether to crop the source portrait or video to the face-cropping space. |
| `--driving_option` | | `Literal["expression-friendly", "pose-friendly"]` | `"expression-friendly"` | Controls how driving motion is adapted. `"expression-friendly"` is suitable for human images. |
| `--driving_multiplier` | | `float` | `1.0` | Multiplier for driving motion, effective when `driving_option` is `"expression-friendly"`. |
| `--audio_priority` | | `Literal['source', 'driving']` | `'driving'` | Determines whether audio is taken from the source or driving video. |
| `--animation_region` | | `Literal["exp", "pose", "lip", "eyes", "all"]` | `"all"` | Specifies the region for animation (expression, pose, lip, eyes, or all). |
| `--det_thresh` | | `float` | `0.15` | Detection threshold for face cropping. |
| `--scale` | | `float` | `2.3` | Scale factor for source image cropping. Larger values result in smaller face areas. |
| `--vy_ratio` | | `float` | `-0.125` | Vertical offset ratio for source image cropping. |
| `--scale_crop_driving_video` | | `float` | `2.2` | Scale factor for driving video cropping. |
| `--vy_ratio_crop_driving_video` | | `float` | `-0.1` | Vertical offset ratio for driving video cropping. |

### Examples

**Basic Animation (Image Source, Video Driving):**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d0.mp4
```

**Video-to-Video Editing (Video Source, Video Driving):**
```bash
python inference.py -s assets/examples/source/s13.mp4 -d assets/examples/driving/d0.mp4
```

**Driving Video Auto-Cropping:**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d13.mp4 --flag_crop_driving_video
```
If auto-cropping results are not optimal, adjust `--scale_crop_driving_video`, `--vx_ratio_crop_driving_video`, and `--vy_ratio_crop_driving_video`.

**Using Motion Templates (for privacy and faster inference):**
```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d5.pkl
```
Motion templates (`.pkl` files) can be generated from driving videos and reused.

### CLI Execution Flow (Human Mode)

The following diagram illustrates the high-level execution flow of the `inference.py` script:

```mermaid
graph TD
    A[User executes inference.py] --> B{tyro.cli(ArgumentConfig)};
    B --> C[ArgumentConfig object];
    C --> D{partial_fields(InferenceConfig, args.__dict__)};
    C --> E{partial_fields(CropConfig, args.__dict__)};
    D --> F[InferenceConfig instance];
    E --> G[CropConfig instance];
    F & G --> H[LivePortraitPipeline(inference_cfg, crop_cfg)];
    H --> I[live_portrait_pipeline.execute(args)];
    I --> J[Generated Animated Video];

    style A fill:#b3e5fc
    style B fill:#c8e6c9
    style C fill:#f0f4c3
    style D fill:#c8e6c9
    style E fill:#c8e6c9
    style F fill:#f0f4c3
    style G fill:#f0f4c3
    style H fill:#ffe0b2
    style I fill:#ffe0b2
    style J fill:#a5d6a7
```
Title: "CLI Execution Flow for Human Portrait Animation"

Sources:
- [inference.py:39-63]()
- [src/config/argument_config.py:14-51]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()
- [src/live_portrait_pipeline.py]()

## 2.2 Animal Portrait Animation CLI

The `inference_animals.py` script provides the command-line interface for animating animal portraits. This mode has specific requirements and limitations compared to human portrait animation.

### Requirements

*   **Operating System:** Currently tested and supported on Linux and Windows with NVIDIA GPUs. macOS is not supported due to the X-Pose dependency.
*   **X-Pose Dependency:** The `MultiScaleDeformableAttention` operator, used by the X-Pose keypoint detection framework, must be built manually. This is typically done once after environment setup.

    ```bash
    cd src/utils/dependencies/XPose/models/UniPose/ops
    python setup.py build install
    cd - # returns to the previous directory
    ```

### Usage

To run the animal portrait animation CLI, execute the `inference_animals.py` script with Python:

```bash
python inference_animals.py [OPTIONS]
```

### Core Arguments

Similar to the human mode, `inference_animals.py` uses arguments defined in `ArgumentConfig` [src/config/argument_config.py:14-51](). However, some features like eye/lip retargeting and stitching are generally not recommended or supported for animal subjects.

| Argument | Alias | Type | Default Value | Description |
| :------- | :---- | :--- | :------------ | :---------- |
| `--source` | `-s` | `str` | `assets/examples/source/s0.jpg` | Path to the source animal portrait (image). |
| `--driving` | `-d` | `str` | `assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `--output_dir` | `-o` | `str` | `animations/` | Directory to save the generated output video. |
| `--flag_stitching` | | `bool` | `True` | **Not recommended for animals.** Set to `False` using `--no_flag_stitching`. |
| `--flag_pasteback` | | `bool` | `True` | **Not recommended for animals.** Set to `False` using `--no_flag_pasteback`. |
| `--driving_multiplier` | | `float` | `1.0` | Multiplier for driving motion. |
| `--flag_use_half_precision` | | `bool` | `True` | Whether to use half-precision (FP16). |
| `--device_id` | | `int` | `0` | GPU device ID to use. |
| `--flag_crop_driving_video` | | `bool` | `False` | Whether to automatically crop the driving video. |
| `--scale_crop_driving_video` | | `float` | `2.2` | Scale factor for driving video cropping. |
| `--vy_ratio_crop_driving_video` | | `float` | `-0.1` | Vertical offset ratio for driving video cropping. |

### Examples

**Basic Animal Animation (Image Source, Motion Template Driving):**
```bash
python inference_animals.py -s assets/examples/source/s39.jpg -d assets/examples/driving/wink.pkl --driving_multiplier 1.75 --no_flag_stitching
```
Note the use of `--no_flag_stitching` as stitching is generally not suitable for animal subjects.

### CLI Execution Flow (Animal Mode)

The execution flow for animal portrait animation is similar to the human mode, but it instantiates `LivePortraitPipelineAnimal` instead of `LivePortraitPipeline`.

```mermaid
graph TD
    A[User executes inference_animals.py] --> B{tyro.cli(ArgumentConfig)};
    B --> C[ArgumentConfig object];
    C --> D{partial_fields(InferenceConfig, args.__dict__)};
    C --> E{partial_fields(CropConfig, args.__dict__)};
    D --> F[InferenceConfig instance];
    E --> G[CropConfig instance];
    F & G --> H[LivePortraitPipelineAnimal(inference_cfg, crop_cfg)];
    H --> I[live_portrait_pipeline_animal.execute(args)];
    I --> J[Generated Animated Animal Video];

    style A fill:#b3e5fc
    style B fill:#c8e6c9
    style C fill:#f0f4c3
    style D fill:#c8e6c9
    style E fill:#c8e6c9
    style F fill:#f0f4c3
    style G fill:#f0f4c3
    style H fill:#ffe0b2
    style I fill:#ffe0b2
    style J fill:#a5d6a7
```
Title: "CLI Execution Flow for Animal Portrait Animation"

Sources:
- [inference_animals.py:36-62]()
- [src/config/argument_config.py:14-51]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()
- [src/live_portrait_pipeline_animal.py]()

## 2.3 Common Utilities and Checks

Both `inference.py` and `inference_animals.py` share common utility functions for initial setup and argument validation.

### FFmpeg Check

Both CLIs perform a quick check to ensure FFmpeg is installed and accessible in the system's PATH. FFmpeg is crucial for video processing tasks such as reading video frames, concatenating results, and merging audio.

The `fast_check_ffmpeg()` function [inference.py:21-26]() (and [inference_animals.py:21-26]()) verifies FFmpeg installation. If not found, an `ImportError` is raised.

### Argument Validation

The `fast_check_args(args: ArgumentConfig)` function [inference.py:29-34]() (and [inference_animals.py:29-34]()) validates the existence of the specified source and driving inputs. If either path does not exist, a `FileNotFoundError` is raised.

### Configuration Instantiation

The `partial_fields` utility function [inference.py:18-19]() (and [inference_animals.py:18-19]()) is used to extract relevant arguments from the main `ArgumentConfig` object and instantiate `InferenceConfig` and `CropConfig` objects. This modular approach ensures that each component receives only the configuration parameters it needs.

Sources:
- [inference.py:18-34]()
- [inference_animals.py:18-34]()
- [src/config/argument_config.py]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()

---

# Page: Human Portrait Animation CLI

# Human Portrait Animation CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [inference.py](inference.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/utils/check_windows_port.py](src/utils/check_windows_port.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents `inference.py`, the command-line interface for animating human portraits using the LivePortrait system. It covers the script's entry point, argument parsing, configuration flow, and execution model. For information about the animal portrait CLI, see [Animal Portrait Animation CLI](#2.2). For details on the core animation pipeline itself, see [LivePortraitPipeline (Human)](#4.1).

---

## Overview

The `inference.py` script serves as the primary command-line entry point for human portrait animation. It accepts a source image or video and a driving video (or motion template), then produces an animated output video. The script handles argument parsing via the `tyro` library, validates inputs, constructs configuration objects, instantiates the animation pipeline, and executes the animation process.

**Sources:** [inference.py](), [readme.md:150-178]()

---

## Script Entry Point and Main Flow

The `main()` function in `inference.py` orchestrates the initialization and execution sequence:

```
1. Parse command-line arguments using tyro.cli(ArgumentConfig)
2. Check for FFmpeg availability
3. Validate source and driving file paths
4. Create specialized configuration objects (InferenceConfig, CropConfig)
5. Instantiate LivePortraitPipeline
6. Execute the pipeline with the parsed arguments
```

The script also handles FFmpeg path resolution for Windows environments by checking for a local `ffmpeg` directory and adding it to the system PATH if present.

**Sources:** [inference.py:36-62]()

---

## Argument Parsing and Configuration

### ArgumentConfig

All user-facing parameters are consolidated into the `ArgumentConfig` dataclass, which is parsed from command-line arguments using `tyro.cli()`. This dataclass includes:

| Category | Key Parameters | Purpose |
|----------|---|---|
| **Input/Output** | `source` (`-s`), `driving` (`-d`), `output_dir` (`-o`) | Specify source portrait/video, driving video/template, and output directory |
| **Inference Control** | `flag_use_half_precision`, `flag_crop_driving_video`, `device_id`, `flag_force_cpu` | Control precision, GPU selection, and preprocessing |
| **Animation Features** | `flag_eye_retargeting`, `flag_lip_retargeting`, `flag_stitching`, `flag_relative_motion` | Enable/disable specific animation features |
| **Motion Control** | `driving_option`, `driving_multiplier`, `driving_smooth_observation_variance` | Control how driving motion is applied |
| **Cropping Parameters** | `det_thresh`, `scale`, `vx_ratio`, `vy_ratio`, `flag_do_rot` | Fine-tune face detection and cropping |
| **Driving Video Cropping** | `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video` | Adjust automatic driving video cropping |

**Sources:** [src/config/argument_config.py:14-57]()

### Configuration Specialization

The `partial_fields()` utility function [inference.py:17-18]() extracts relevant fields from `ArgumentConfig` to create specialized configuration objects:

- **InferenceConfig**: Contains model checkpoint paths, runtime flags (half-precision, torch.compile), and animation parameters. Passed to `LivePortraitWrapper` for model loading.
- **CropConfig**: Contains face detection thresholds and cropping adjustments. Passed to `Cropper` for preprocessing.

This modular approach ensures each component receives only the configuration it needs.

**Sources:** [inference.py:17-18](), [src/config/inference_config.py:18-71]()

---

## Input Validation

The `fast_check_args()` function validates that both source and driving files exist before pipeline execution. The script also verifies FFmpeg availability via `fast_check_ffmpeg()`, which is critical for video processing.

**Sources:** [inference.py:21-33]()

---

## Pipeline Instantiation and Execution

Once configurations are prepared, the script instantiates `LivePortraitPipeline` with the specialized configs:

```python
live_portrait_pipeline = LivePortraitPipeline(
    inference_cfg=inference_cfg,
    crop_cfg=crop_cfg
)
```

The pipeline is then executed with the full `ArgumentConfig`:

```python
live_portrait_pipeline.execute(args)
```

The `execute()` method handles the complete animation workflow: preprocessing, feature extraction, motion transformation, and output generation.

**Sources:** [inference.py:56-62]()

---

## Configuration and Instantiation Flow Diagram

The following diagram illustrates how arguments flow through the system from CLI parsing to pipeline execution:

```mermaid
graph TD
    CLI["Command-line Arguments<br/>(e.g., -s source.jpg -d driving.mp4)"]
    
    TYRO["tyro.cli<br/>ArgumentConfig"]
    
    ARGCONFIG["ArgumentConfig<br/>(All user parameters)"]
    
    PARTIAL_INF["partial_fields<br/>InferenceConfig"]
    PARTIAL_CROP["partial_fields<br/>CropConfig"]
    
    INFCONFIG["InferenceConfig<br/>(Model paths, runtime flags)"]
    CROPCONFIG["CropConfig<br/>(Detection thresholds, cropping)"]
    
    PIPELINE_INIT["LivePortraitPipeline.__init__<br/>(inference_cfg, crop_cfg)"]
    
    PIPELINE["LivePortraitPipeline<br/>(Ready to execute)"]
    
    EXECUTE["pipeline.execute<br/>(ArgumentConfig)"]
    
    OUTPUT["Animated Video Output"]
    
    CLI --> TYRO
    TYRO --> ARGCONFIG
    
    ARGCONFIG --> PARTIAL_INF
    ARGCONFIG --> PARTIAL_CROP
    
    PARTIAL_INF --> INFCONFIG
    PARTIAL_CROP --> CROPCONFIG
    
    INFCONFIG --> PIPELINE_INIT
    CROPCONFIG --> PIPELINE_INIT
    
    PIPELINE_INIT --> PIPELINE
    
    ARGCONFIG --> EXECUTE
    PIPELINE --> EXECUTE
    
    EXECUTE --> OUTPUT
```

**Sources:** [inference.py:36-62](), [src/config/argument_config.py](), [src/config/inference_config.py]()

---

## Common Usage Examples

### Basic Animation (Image to Video)

```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d0.mp4
```

Animates a static portrait image using motion from a driving video.

### Video-to-Video Animation

```bash
python inference.py -s assets/examples/source/s13.mp4 -d assets/examples/driving/d0.mp4
```

Animates a source video using motion from a driving video (portrait video editing).

### Automatic Driving Video Cropping

```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d13.mp4 --flag_crop_driving_video
```

Enables automatic 1:1 aspect ratio cropping of the driving video. Fine-tune with `--scale_crop_driving_video` and `--vy_ratio_crop_driving_video` if needed.

### Motion Template Usage

```bash
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d5.pkl
```

Uses a pre-generated motion template (`.pkl` file) instead of a video. Motion templates contain only keypoint data, protecting privacy and accelerating inference.

### Custom Output Directory

```bash
python inference.py -s source.jpg -d driving.mp4 -o custom_output/
```

Specifies a custom output directory for the animated video.

**Sources:** [readme.md:150-225]()

---

## Key Features and Flags

### Animation Control

- **`--flag_stitching`** (default: True): Enables stitching to blend the animated face with the original background. Recommended for small head movements; disable for large movements or animal subjects.
- **`--flag_relative_motion`** (default: True): Uses relative motion from the driving video rather than absolute pose.
- **`--flag_pasteback`** (default: True): Pastes the animated face back into the original image space.
- **`--flag_do_crop`** (default: True): Crops the source to face-cropping space before animation.

### Retargeting (Experimental)

- **`--flag_eye_retargeting`** (default: False): Transfers eye-open ratio from driving frames to source.
- **`--flag_lip_retargeting`** (default: False): Transfers lip-open ratio from driving frames to source.
- **`--flag_normalize_lip`** (default: False): Closes lips before animation (only when retargeting is disabled).

### Motion Control

- **`--driving_option`** (default: "expression-friendly"): 
  - `"expression-friendly"`: Adapts driving motion with global multiplier; suitable for human images.
  - `"pose-friendly"`: Uses driving motion as-is; suitable for large pose changes.
- **`--driving_multiplier`** (default: 1.0): Scales expression magnitude when using "expression-friendly" mode.
- **`--driving_smooth_observation_variance`** (default: 3e-7): Smoothing strength for source video animation; higher values increase smoothness.

### Performance and Precision

- **`--flag_use_half_precision`** (default: True): Uses FP16 inference for faster computation. Disable if black boxes appear (GPU incompatibility).
- **`--flag_force_cpu`** (default: False): Forces CPU inference (experimental).
- **`--device_id`** (default: 0): Selects GPU device ID.

### Cropping and Detection

- **`--det_thresh`** (default: 0.15): Face detection threshold; lower values increase recall.
- **`--scale`** (default: 2.3): Face crop scale; larger values produce smaller crops.
- **`--vx_ratio`** (default: 0): Horizontal offset ratio for face crop.
- **`--vy_ratio`** (default: -0.125): Vertical offset ratio for face crop.
- **`--flag_do_rot`** (default: True): Applies rotation alignment during cropping.

**Sources:** [src/config/argument_config.py:20-50](), [readme.md:200-217]()

---

## Help and Discovery

To view all available arguments and their descriptions:

```bash
python inference.py -h
```

This displays the full `ArgumentConfig` with all parameters, default values, and help text.

**Sources:** [readme.md:176-178]()

---

## Error Handling

The script performs several validation checks:

1. **FFmpeg Check**: Verifies FFmpeg and FFprobe are installed and accessible. If missing, raises `ImportError` with installation instructions.
2. **File Existence**: Checks that source and driving files exist. Raises `FileNotFoundError` if not found.
3. **Path Resolution**: Handles Windows-specific FFmpeg path resolution by checking for a local `ffmpeg` directory.

**Sources:** [inference.py:21-50]()

---

## Output

The script generates an animated video in the specified output directory (default: `animations/`). The output filename is constructed from the source and driving basenames, e.g., `s9--d0_concat.mp4`.

The output video includes:
- **Driving video** (left panel)
- **Source image/video** (middle panel)
- **Generated animation** (right panel)

If the driving video contains audio, it is automatically merged into the output. The output FPS matches the driving video FPS.

**Sources:** [readme.md:161-165](), [src/utils/video.py:189-206]()

---

## Related Pages

- For details on the core animation pipeline, see [LivePortraitPipeline (Human)](#4.1)
- For configuration system details, see [Configuration System](#5)
- For video processing utilities, see [Video Processing Utilities](#6.1)
- For the animal portrait CLI, see [Animal Portrait Animation CLI](#2.2)

---

# Page: Animal Portrait Animation CLI

# Animal Portrait Animation CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app_animals.py](app_animals.py)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/animal_landmark_runner.py](src/utils/animal_landmark_runner.py)
- [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu](src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu)
- [src/utils/video.py](src/utils/video.py)

</details>



This document provides detailed information on using the command-line interface (CLI) for animating animal portraits within the LivePortrait system. It covers the setup requirements, command-line arguments, and specific features available for `inference_animals.py`. For information on animating human portraits, see [2.1](). For general concepts and terminology, refer to [1.2]().

## Purpose and Scope

The `inference_animals.py` script enables users to animate static animal portrait images or videos using a driving video or motion template. This CLI tool is designed for direct execution and offers granular control over the animation process through various command-line arguments. This document focuses on the usage and specific considerations for the animal animation mode, including its dependencies and feature limitations compared to the human animation mode.

## System Overview

The animal portrait animation CLI leverages the `LivePortraitPipelineAnimal` to orchestrate the animation process. This pipeline utilizes specialized models for animal subjects and integrates with the X-Pose library for animal keypoint detection.

### Animal Animation Pipeline

The following diagram illustrates the high-level architecture and data flow specific to the animal animation CLI.

```mermaid
graph TD
    A[User Input: inference_animals.py] --> B{ArgumentConfig<br/>(CLI Parameters)}
    B --> C[InferenceConfig]
    B --> D[CropConfig]
    C --> E[LivePortraitWrapperAnimal<br/>(Animal Models)]
    D --> F[Cropper<br/>(Animal Face Detection)]
    E --> G[LivePortraitPipelineAnimal.__init__]
    F --> G
    G --> H[LivePortraitPipelineAnimal.execute]
    H --> I[X-Pose<br/>(Animal Keypoint Detection)]
    H --> J[FFmpeg/FFprobe<br/>(Video/Audio Processing)]
    H --> K[Output Video/Image]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#c3e6cb,stroke:#333,stroke-width:2px
    style C fill:#c3e6cb,stroke:#333,stroke-width:2px
    style D fill:#c3e6cb,stroke:#333,stroke-width:2px
    style E fill:#ffe0b2,stroke:#333,stroke-width:2px
    style F fill:#bbdefb,stroke:#333,stroke-width:2px
    style G fill:#e0f2f1,stroke:#333,stroke-width:2px
    style H fill:#a7ffeb,stroke:#333,stroke-width:2px
    style I fill:#ffccbc,stroke:#333,stroke-width:2px
    style J fill:#ffccbc,stroke:#333,stroke-width:2px
    style K fill:#dcedc8,stroke:#333,stroke-width:2px
```
Sources:
- [inference_animals.py:1-67]()
- [src/config/argument_config.py:1-57]()
- [src/config/inference_config.py]()
- [src/config/crop_config.py]()
- [src/live_portrait_pipeline_animal.py]()
- [src/utils/animal_landmark_runner.py]()
- [src/utils/video.py]()

## Prerequisites

Before running `inference_animals.py`, ensure the following:

1.  **FFmpeg Installation**: FFmpeg (including `ffmpeg` and `ffprobe`) must be installed and accessible in your system's PATH. The script performs a check for FFmpeg [inference_animals.py:44-48]().
2.  **X-Pose Dependency**: The animal animation mode relies on the X-Pose library for animal keypoint detection. This requires building a custom CUDA operation named `MultiScaleDeformableAttention`.
    *   Navigate to the X-Pose operations directory: `cd src/utils/dependencies/XPose/models/UniPose/ops`
    *   Build and install the operation: `python setup.py build install`
    *   Return to the main directory: `cd -`
    *   This step is crucial and is only supported on Linux and Windows with NVIDIA GPUs. macOS with Apple Silicon does not support X-Pose, therefore animal mode is not available on macOS [readme.md:125-129]().
3.  **Pretrained Weights**: Download the animal-specific pretrained weights and place them in the `./pretrained_weights` directory. Refer to [1.1]() for detailed instructions on downloading weights.

## Command-Line Arguments

The `inference_animals.py` script accepts various arguments to control the animation process. These arguments are defined in the `ArgumentConfig` class [src/config/argument_config.py:14-57]() and are parsed using `tyro`.

### Core Arguments

| Argument | Alias | Type | Default Value | Description |
| :------- | :---- | :--- | :------------ | :---------- |
| `--source` | `-s` | `str` | `assets/examples/source/s0.jpg` | Path to the source animal portrait image. |
| `--driving` | `-d` | `str` | `assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `--output_dir` | `-o` | `str` | `animations/` | Directory to save the output animated video. |

### Inference Control

| Argument | Type | Default Value | Description |
| :------- | :--- | :------------ | :---------- |
| `--flag_use_half_precision` | `bool` | `True` | Whether to use half-precision (FP16) inference. Set to `False` if black boxes appear due to GPU incompatibility. |
| `--flag_crop_driving_video` | `bool` | `False` | Whether to automatically crop the driving video. Recommended for custom driving videos. |
| `--device_id` | `int` | `0` | GPU device ID to use. |
| `--flag_force_cpu` | `bool` | `False` | Force CPU inference (Work In Progress). |
| `--flag_stitching` | `bool` | `True` | Whether to use stitching. **For animal mode, it is recommended to set this to `False`** [assets/docs/changelog/2024-08-02.md:21](). |
| `--flag_relative_motion` | `bool` | `True` | Whether to use relative motion. |
| `--flag_pasteback` | `bool` | `True` | Whether to paste-back/stitch the animated face onto the original image space. **For animal mode, this is not recommended** [assets/docs/changelog/2024-08-02.md:21](). |
| `--flag_do_crop` | `bool` | `True` | Whether to crop the source portrait to the face-cropping space. |
| `--driving_option` | `Literal["expression-friendly", "pose-friendly"]` | `"expression-friendly"` | Driving motion adaptation strategy. For animals, `expression-friendly` is generally suitable. |
| `--driving_multiplier` | `float` | `1.0` | Multiplier for driving intensity. Only used when `driving_option` is `"expression-friendly"`. |
| `--audio_priority` | `Literal['source', 'driving']` | `'driving'` | Determines whether to use audio from the source or driving video. |
| `--animation_region` | `Literal["exp", "pose", "lip", "eyes", "all"]` | `"all"` | The region where animation is performed. For animals, the feature set is limited [Diagram 4](). |

### Cropping Arguments

These arguments control the cropping behavior for both source and driving inputs.

| Argument | Type | Default Value | Description |
| :------- | :--- | :------------ | :---------- |
| `--det_thresh` | `float` | `0.15` | Detection threshold for face detection. |
| `--scale` | `float` | `2.3` | Scale factor for source image cropping. A larger value results in a smaller face area. |
| `--vx_ratio` | `float` | `0` | X-axis offset ratio for source image cropping. |
| `--vy_ratio` | `float` | `-0.125` | Y-axis offset ratio for source image cropping. |
| `--flag_do_rot` | `bool` | `True` | Whether to perform rotation during source cropping. |
| `--source_max_dim` | `int` | `1280` | Maximum dimension (height or width) for the source image/video. |
| `--source_division` | `int` | `2` | Ensures source image/video dimensions are divisible by this number. |
| `--scale_crop_driving_video` | `float` | `2.2` | Scale factor for driving video cropping. |
| `--vx_ratio_crop_driving_video` | `float` | `0.` | X-axis offset ratio for driving video cropping. |
| `--vy_ratio_crop_driving_video` | `float` | `-0.1` | Y-axis offset ratio for driving video cropping. |

Sources:
- [src/config/argument_config.py:14-57]()

## Usage Examples

To run an animal animation, execute `inference_animals.py` with the desired source image and driving input.

### Basic Animation with a Motion Template

This example animates an animal image using a pre-generated motion template (`.pkl` file). Note the use of `--no_flag_stitching` as recommended for animal mode.

```bash
python inference_animals.py -s assets/examples/source/s39.jpg -d assets/examples/driving/wink.pkl --driving_multiplier 1.75 --no_flag_stitching
```
Sources:
- [readme.md:193-194]()

### Animation with a Driving Video and Auto-Cropping

If using a driving video, it is recommended to enable auto-cropping for optimal results.

```bash
python inference_animals.py -s assets/examples/source/s40.jpg -d assets/examples/driving/d6.mp4 --flag_crop_driving_video --no_flag_stitching
```

### Output

Upon successful execution, an output MP4 file will be generated in the `output_dir` (default: `animations/`). The filename will typically follow the pattern `s<source_id>--<driving_id>_concat.mp4`. This file includes the driving video, the input source, and the generated animated result concatenated together [readme.md:195-196]().

## Feature Limitations for Animal Mode

It is important to note that the animal animation mode has certain feature limitations compared to the human animation mode:

*   **No Stitching/Retargeting**: The current animal models do not support stitching or retargeting functionalities. It is recommended to disable stitching (`--no_flag_stitching`) and avoid paste-back (`--no_flag_pasteback`) when animating animals [assets/docs/changelog/2024-08-02.md:21]().
*   **Platform Support**: Animal mode is primarily tested and supported on Linux and Windows with NVIDIA GPUs due to the X-Pose dependency [readme.md:181](). macOS with Apple Silicon is not supported for animal animation [readme.md:125-129]().

These differences are summarized in the following diagram:

### Human vs. Animal Mode Differences

```mermaid
graph TD
    subgraph "Human Mode"
        H_Entry["inference.py"]
        H_Pipeline["LivePortraitPipeline"]
        H_Wrapper["LivePortraitWrapper"]
        H_Models["Human-specific Models"]
        H_Cropper["Cropper (Human Face Detection)"]
        H_Features["Full Feature Set (Stitching, Retargeting, Pose/Exp Control)"]
        H_Platforms["Linux, Windows, macOS"]
        H_Hardware["NVIDIA GPU, Apple Silicon, CPU"]
    end

    subgraph "Animal Mode"
        A_Entry["inference_animals.py"]
        A_Pipeline["LivePortraitPipelineAnimal"]
        A_Wrapper["LivePortraitWrapperAnimal"]
        A_Models["Animal-specific Models"]
        A_Cropper["Cropper (Animal Face Detection via X-Pose)"]
        A_Features["Limited Features (No Stitching/Retargeting)"]
        A_Platforms["Linux, Windows (NVIDIA GPU only)"]
        A_Hardware["NVIDIA GPU"]
    end

    H_Entry --> H_Pipeline
    H_Pipeline --> H_Wrapper
    H_Pipeline --> H_Cropper
    H_Wrapper --> H_Models
    A_Entry --> A_Pipeline
    A_Pipeline --> A_Wrapper
    A_Pipeline --> A_Cropper
    A_Wrapper --> A_Models
    A_Cropper --> "X-Pose"

    H_Features --> H_Pipeline
    A_Features --> A_Pipeline

    style H_Entry fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Pipeline fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Wrapper fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Models fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Cropper fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Features fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Platforms fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px
    style H_Hardware fill:#e0f7fa,stroke:#00bcd4,stroke-width:2px

    style A_Entry fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Pipeline fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Wrapper fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Models fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Cropper fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Features fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Platforms fill:#fff3e0,stroke:#ff9800,stroke-width:2px
    style A_Hardware fill:#fff3e0,stroke:#ff9800,stroke-width:2px
```
Sources:
- [readme.md:181]()
- [readme.md:125-129]()
- [assets/docs/changelog/2024-08-02.md:21]()
- [inference_animals.py:1-67]()
- [src/live_portrait_pipeline_animal.py]()
- [src/live_portrait_wrapper_animal.py]()
- [src/utils/cropper.py]()
- [src/utils/animal_landmark_runner.py]()

## Troubleshooting

*   **FFmpeg Not Found**: If you encounter an `ImportError` regarding FFmpeg, ensure it is correctly installed and its executables (`ffmpeg`, `ffprobe`) are in your system's PATH. Refer to the official FFmpeg documentation for installation instructions.
*   **X-Pose Build Errors**: Issues during the `MultiScaleDeformableAttention` build process often relate to CUDA version compatibility with PyTorch. Verify your CUDA version and install the corresponding PyTorch version as described in [1.1]().
*   **Black Boxes in Output**: If the output video contains black boxes, try setting `--flag_use_half_precision` to `False`. This can occur due to GPU incompatibility with FP16 inference.
*   **Poor Animal Animation Quality**: Ensure `--no_flag_stitching` and `--no_flag_pasteback` are used for animal animations, as these features are not optimized for animal models.
*   **Unsupported Platform**: Animal mode is not supported on macOS. If you attempt to run it on macOS, you will encounter errors related to X-Pose.

---

# Page: Gradio Web Interfaces

# Gradio Web Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [app_animals.py](app_animals.py)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the Gradio-based web user interfaces provided by LivePortrait for interactive portrait animation. The Gradio interfaces expose the core animation pipeline through a browser-based graphical interface, allowing users to upload source images or videos, select driving inputs, configure animation parameters, and perform real-time retargeting operations without writing code.

LivePortrait provides two main Gradio interfaces: one for human portrait animation ([app.py](#3.1)) and one for animal portrait animation ([app_animals.py](#3.2)). Both interfaces are built on top of the `GradioPipeline` and `GradioPipelineAnimal` classes, which orchestrate the underlying animation logic.

For information about command-line interfaces, see [Command-Line Interfaces (CLI)](#2). For details about the core animation pipeline that powers these interfaces, see [Core Animation Pipeline](#4).

---

## Overview of Gradio Interface Architecture

The Gradio interfaces follow a consistent architectural pattern: they parse command-line arguments using `tyro`, instantiate configuration objects, initialize a pipeline wrapper, and then define interactive Gradio components that bind user inputs to pipeline execution functions.

### High-Level Flow

```mermaid
graph TD
    A["User launches app.py<br/>or app_animals.py"]
    B["tyro.cli parses<br/>ArgumentConfig"]
    C["partial_fields creates<br/>InferenceConfig & CropConfig"]
    D["GradioPipeline or<br/>GradioPipelineAnimal<br/>instantiated"]
    E["Gradio Blocks interface<br/>defined with components"]
    F["User interacts with<br/>web UI in browser"]
    G["Component callbacks invoke<br/>pipeline execution methods"]
    H["Results displayed in<br/>Gradio output components"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> F
    
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
    style G fill:none,stroke:black
```

Sources: [app.py:1-56](), [app_animals.py:1-56]()

---

## Human Portrait Gradio Interface (app.py)

The human portrait interface is launched via `python app.py` and provides comprehensive controls for portrait animation, image retargeting, and video retargeting.

### Initialization and Configuration

[app.py:31-56]() shows the initialization sequence:

1. `tyro.cli(ArgumentConfig)` parses command-line arguments
2. `partial_fields()` utility extracts relevant fields to create `InferenceConfig` and `CropConfig`
3. `GradioPipeline` is instantiated with these configurations
4. Optional Gradio temp directory is configured

### Interface Structure

The human interface is organized into three main sections:

| Section | Purpose | Key Components |
|---------|---------|-----------------|
| **Portrait Animation** | Animate static images or videos with driving video/image/template | Source image/video tabs, driving video/image/pickle tabs, animation options |
| **Image Retargeting** | Apply precise facial expression and pose edits to a single image | Facial movement sliders, expression sliders, retargeting input/output |
| **Video Retargeting** | Apply lip-sync and smoothing to source video | Video input, lip retargeting slider, motion smoothing control |

### Portrait Animation Tab

The animation section [app.py:129-306]() provides:

**Source Input Options** [app.py:135-178]():
- Tab-based selection between source image and source video
- Example galleries for quick testing
- Cropping options: `flag_do_crop_input`, `scale`, `vx_ratio`, `vy_ratio`

**Driving Input Options** [app.py:180-239]():
- Three tabs for driving input types:
  - Driving video (`driving_video_input`)
  - Driving image (`driving_image_input`)
  - Motion template pickle file (`driving_video_pickle_input`)
- Cropping options for driving video: `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`

**Animation Controls** [app.py:241-251]():
- `flag_normalize_lip`: Normalize lip to closed state before animation
- `flag_relative_input`: Use relative motion
- `flag_remap_input`: Paste-back animated face to original image space
- `flag_stitching_input`: Enable stitching for small head movements
- `animation_region`: Control which facial regions animate ("exp", "pose", "lip", "eyes", "all")
- `driving_option_input`: "expression-friendly" or "pose-friendly" mode
- `driving_multiplier`: Scale driving motion intensity (image-to-video only)
- `driving_smooth_observation_variance`: Motion smoothing strength (video-to-video only)

**Output Components** [app.py:254-266]():
- `output_video_i2v`: Animated video in cropped space
- `output_video_concat_i2v`: Animated video with driving/source concatenation
- `output_image_i2i`: Animated image in cropped space (for image-driven mode)
- `output_image_concat_i2i`: Animated image with concatenation

**Execution Binding** [app.py:431-460]():
The "🚀 Animate" button binds to `gpu_wrapped_execute_video()`, which calls `gradio_pipeline.execute_video()` with all input parameters.

### Image Retargeting Tab

The image retargeting section [app.py:308-386]() enables precise facial editing through sliders:

**Facial Movement Sliders** [app.py:318-326]():
- `head_pitch_slider`: Relative pitch adjustment (-15 to +15 degrees)
- `head_yaw_slider`: Relative yaw adjustment (-25 to +25 degrees)
- `head_roll_slider`: Relative roll adjustment (-15 to +15 degrees)
- `mov_x`, `mov_y`, `mov_z`: 3D position adjustments

**Facial Expression Sliders** [app.py:328-340]():
- `lip_variation_zero`: Pouting adjustment
- `lip_variation_one`: Pursing adjustment
- `lip_variation_two`: Grin adjustment
- `lip_variation_three`: Lip open/close adjustment
- `smile`: Smile intensity
- `wink`: Wink animation
- `eyebrow`: Eyebrow position
- `eyeball_direction_x`, `eyeball_direction_y`: Eye gaze direction

**Retargeting Controls** [app.py:310-315]():
- `flag_do_crop_input_retargeting_image`: Enable source cropping
- `flag_stitching_retargeting_input`: Enable stitching
- `retargeting_source_scale`: Crop scale adjustment
- `eye_retargeting_slider`: Target eye-open ratio
- `lip_retargeting_slider`: Target lip-open ratio

**Slider Change Binding** [app.py:469-480]():
Each slider is bound to `gpu_wrapped_execute_image_retargeting()`, which calls `gradio_pipeline.execute_image_retargeting()` to update the output in real-time.

**Reset Functionality** [app.py:71-72](), [app.py:342-351]():
The reset button restores all sliders to default values via `reset_sliders()`.

### Video Retargeting Tab

The video retargeting section [app.py:387-428]() applies modifications to source videos:

**Controls** [app.py:389-394]():
- `flag_do_crop_input_retargeting_video`: Enable source cropping
- `video_retargeting_source_scale`: Crop scale
- `video_lip_retargeting_slider`: Target lip-open ratio
- `driving_smooth_observation_variance_retargeting`: Motion smoothing strength
- `video_retargeting_silence`: Keep lips silent (no lip movement)

**Execution** [app.py:482-487]():
The "🚗 Retargeting Video" button invokes `gpu_wrapped_execute_video_retargeting()`, which calls `gradio_pipeline.execute_video_retargeting()`.

### Component Definitions

[app.py:97-127]() pre-defines all Gradio components used throughout the interface:

```
retargeting_source_scale = gr.Number(...)
eye_retargeting_slider = gr.Slider(...)
lip_retargeting_slider = gr.Slider(...)
head_pitch_slider = gr.Slider(...)
... (and many more)
```

This approach allows components to be reused and rendered in multiple locations within the interface.

Sources: [app.py:1-494]()

---

## Animal Portrait Gradio Interface (app_animals.py)

The animal portrait interface is launched via `python app_animals.py` and provides a simplified interface optimized for animal subjects. It does not support stitching or retargeting features, as these are not applicable to animal animation.

### Initialization

[app_animals.py:31-55]() follows the same initialization pattern as the human interface:

1. Parse `ArgumentConfig` via `tyro.cli()`
2. Create `InferenceConfig` and `CropConfig` via `partial_fields()`
3. Instantiate `GradioPipelineAnimal`
4. Configure Gradio temp directory if specified

### Interface Structure

The animal interface is simpler than the human interface, with a single main animation section:

| Section | Purpose | Key Components |
|---------|---------|-----------------|
| **Animal Portrait Animation** | Animate animal images with driving video or motion template | Source image input, driving pickle/video tabs, animation options |

### Source Input

[app_animals.py:91-115]() provides:
- Single source image input (animals mode does not support video sources)
- Example gallery with animal images (cats and dogs)
- Cropping options: `flag_do_crop_input`, `scale`, `vx_ratio`, `vy_ratio`

### Driving Input

[app_animals.py:118-159]() offers two driving input modes:

**Driving Pickle Tab** [app_animals.py:119-134]():
- Motion template files (`.pkl` format)
- Examples: "wink.pkl", "shy.pkl", "aggrieved.pkl", "open_lip.pkl", "laugh.pkl", "talking.pkl", "shake_face.pkl"

**Driving Video Tab** [app_animals.py:135-149]():
- Standard video files for driving animation
- Cropping options: `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`

### Animation Options

[app_animals.py:161-166]() provides minimal animation controls:
- `flag_stitching`: Disabled by default (not recommended for animals)
- `flag_remap_input`: Paste-back option (not recommended for animals)
- `driving_multiplier`: Scale driving motion intensity

### Output Components

[app_animals.py:77-82]() defines:
- `output_video_i2v`: Animated video in cropped space
- `output_video_concat_i2v`: Concatenated result with source
- `output_video_i2v_gif`: GIF version of animated result

### Execution Binding

[app_animals.py:222-243]() binds the "🚀 Animate" button to `gpu_wrapped_execute_video()`, which calls `gradio_pipeline_animal.execute_video()` with all parameters.

Sources: [app_animals.py:1-250]()

---

## GradioPipeline and GradioPipelineAnimal Classes

The `GradioPipeline` and `GradioPipelineAnimal` classes encapsulate the logic for executing animation operations triggered by Gradio interface callbacks.

### Key Methods

Both pipeline classes provide the following execution methods:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `execute_video()` | Animate source image/video with driving video/image/template | "🚀 Animate" button |
| `execute_image_retargeting()` | Apply facial edits to image via sliders | Slider change events (human only) |
| `execute_video_retargeting()` | Apply lip-sync and smoothing to video | "🚗 Retargeting Video" button (human only) |
| `init_retargeting_image()` | Initialize retargeting sliders based on source image | Source image upload (human only) |

These methods handle:
- Input validation and preprocessing
- Calling the underlying `LivePortraitPipeline` or `LivePortraitPipelineAnimal`
- Post-processing and formatting results for Gradio output components
- Error handling and user feedback

Sources: [app.py:59-68](), [app_animals.py:57-58]()

---

## Configuration Flow

The configuration system bridges command-line arguments and Gradio UI inputs to the core pipeline.

### Configuration Classes

```mermaid
graph LR
    A["ArgumentConfig<br/>All CLI/UI parameters"]
    B["partial_fields utility"]
    C["InferenceConfig<br/>Model & runtime params"]
    D["CropConfig<br/>Face detection params"]
    E["GradioPipeline<br/>or GradioPipelineAnimal"]
    
    A -->|extract relevant fields| B
    B -->|create| C
    B -->|create| D
    C --> E
    D --> E
    
    style A fill:none,stroke:black
    style B fill:none,stroke:black
    style C fill:none,stroke:black
    style D fill:none,stroke:black
    style E fill:none,stroke:black
```

The `partial_fields()` utility [app.py:19-20]() extracts only the fields relevant to each configuration class:

```python
def partial_fields(target_class, kwargs):
    return target_class(**{k: v for k, v in kwargs.items() if hasattr(target_class, k)})
```

This allows `ArgumentConfig` to contain all possible parameters while each specialized config receives only its relevant subset.

Sources: [app.py:19-20](), [app_animals.py:19-20](), [src/config/argument_config.py:1-58]()

---

## Input/Output Data Flow

The following diagram shows how data flows through a typical animation operation:

```mermaid
graph LR
    A["User uploads<br/>source image/video"]
    B["User selects<br/>driving video/image/pkl"]
    C["User configures<br/>animation parameters"]
    D["User clicks<br/>Animate button"]
    E["gpu_wrapped_execute_video<br/>collects all inputs"]
    F["GradioPipeline.execute_video<br/>processes inputs"]
    G["LivePortraitPipeline.execute<br/>core animation logic"]
    H["Results formatted<br/>for Gradio output"]
    I["Output components<br/>display results"]
    
    A --> E
    B --> E
    C --> E
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    style E fill:none,stroke:black
    style F fill:none,stroke:black
    style G fill:none,stroke:black
    style H fill:none,stroke:black
```

Sources: [app.py:431-460](), [app_animals.py:222-243]()

---

## FFmpeg Dependency Check

Both interfaces verify FFmpeg availability before launching [app.py:23-42](), [app_animals.py:23-42]():

```python
def fast_check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        return True
    except:
        return False

if not fast_check_ffmpeg():
    raise ImportError(
        "FFmpeg is not installed. Please install FFmpeg (including ffmpeg and ffprobe) before running this script. https://ffmpeg.org/download.html"
    )
```

This ensures that video processing operations will succeed. The interfaces also check for a local `ffmpeg` directory and add it to the system PATH if present [app.py:35-37](), [app_animals.py:35-37]().

Sources: [app.py:23-42](), [app_animals.py:23-42]()

---

## Launching the Interfaces

### Human Interface

```bash
python app.py
```

Optional arguments:
- `--server_port PORT`: Specify port (default: 8890)
- `--share`: Create public shareable link
- `--server_name NAME`: Set server name (default: "127.0.0.1", use "0.0.0.0" for broadcast)
- `--flag_do_torch_compile`: Enable torch.compile optimization (Linux/Windows only)
- `--gradio_temp_dir DIR`: Directory for temporary Gradio files

### Animal Interface

```bash
python app_animals.py
```

Supports the same optional arguments as the human interface.

Sources: [readme.md:222-246](), [src/config/argument_config.py:52-57]()

---

## Example Galleries

Both interfaces include pre-configured example galleries to help users quickly test the system without uploading their own files.

### Human Interface Examples

**Portrait Animation Examples** [app.py:79-94]():
- Image-to-video (i2v) examples: pairs of source images and driving videos
- Video-to-video (v2v) examples: source videos with driving videos

**Retargeting Examples** [app.py:356-370](), [app.py:401-412]():
- Image retargeting: example source images for facial editing
- Video retargeting: example source videos for lip-sync and smoothing

### Animal Interface Examples

**Animal Animation Examples** [app_animals.py:65-74]():
- Pickle-based examples: animal images with motion templates
- Video-based examples: animal images with driving videos

Sources: [app.py:79-94](), [app.py:139-226](), [app_animals.py:65-74](), [app_animals.py:93-149]()

---

## Theme and Styling

Both interfaces use Gradio's "Soft" theme with the "Plus Jakarta Sans" Google Font [app.py:129](), [app_animals.py:85]():

```python
with gr.Blocks(theme=gr.themes.Soft(font=[gr.themes.GoogleFont("Plus Jakarta Sans")])) as demo:
```

This provides a consistent, modern appearance across both interfaces.

Sources: [app.py:129](), [app_animals.py:85]()

---

## Summary of Key Differences: Human vs. Animal

| Feature | Human | Animal |
|---------|-------|--------|
| Source input | Image or video | Image only |
| Driving input | Video, image, or pickle | Video or pickle |
| Stitching | Supported (default: True) | Not supported (default: False) |
| Retargeting | Full support (eyes, lips, pose, expression) | Not supported |
| Image retargeting tab | Yes | No |
| Video retargeting tab | Yes | No |
| Animation region control | Yes | No |
| Driving option modes | expression-friendly, pose-friendly | Single mode |
| Output formats | Video, image, concatenated | Video, GIF, concatenated |

Sources: [app.py:1-494](), [app_animals.py:1-250]()

---

# Page: Human Portrait Gradio UI

# Human Portrait Gradio UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [assets/docs/changelog/2024-07-24.md](assets/docs/changelog/2024-07-24.md)
- [assets/docs/editing-portrait-2024-08-06.jpg](assets/docs/editing-portrait-2024-08-06.jpg)
- [assets/docs/pose-edit-2024-07-24.jpg](assets/docs/pose-edit-2024-07-24.jpg)
- [assets/examples/driving/d20.mp4](assets/examples/driving/d20.mp4)
- [assets/examples/source/s22.jpg](assets/examples/source/s22.jpg)
- [assets/examples/source/s23.jpg](assets/examples/source/s23.jpg)
- [assets/examples/source/s42.jpg](assets/examples/source/s42.jpg)
- [assets/gradio/gradio_description_retargeting.md](assets/gradio/gradio_description_retargeting.md)
- [assets/gradio/gradio_description_retargeting_video.md](assets/gradio/gradio_description_retargeting_video.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the Gradio-based web interface for animating human portraits within the LivePortrait project. It covers the interface's layout, input/output components, and various controls for animation and retargeting. For information on the command-line interface for human portrait animation, see [2.1](). For details on the Gradio UI for animal portraits, see [3.2]().

## Purpose and Scope

The `app.py` script provides a user-friendly graphical interface for interacting with the LivePortrait human animation pipeline. It allows users to upload source images or videos, driving videos or motion templates, and then configure various animation parameters through interactive sliders and checkboxes. The UI supports both basic animation (image/video to video) and advanced retargeting features, including facial expression and pose control.

## Gradio UI Initialization

The Gradio UI is launched by executing the `app.py` script. During initialization, it parses command-line arguments using `tyro` to configure the underlying inference and cropping parameters. It then instantiates a `GradioPipeline` object, which orchestrates the core LivePortrait functionalities.

```mermaid
graph TD
    A[User executes app.py] --> B{tyro.cli(ArgumentConfig)};
    B --> C[ArgumentConfig object];
    C --> D[partial_fields(InferenceConfig, args.__dict__)];
    C --> E[partial_fields(CropConfig, args.__dict__)];
    D --> F[InferenceConfig object];
    E --> G[CropConfig object];
    F & G & C --> H[GradioPipeline(inference_cfg, crop_cfg, args)];
    H --> I[Gradio UI Launched];
    I --> J[app.py:59-70: gpu_wrapped_execute_video, gpu_wrapped_execute_image_retargeting, gpu_wrapped_execute_video_retargeting];
    J --> K[GradioPipeline.execute_video, GradioPipeline.execute_image_retargeting, GradioPipeline.execute_video_retargeting];

    style A fill:#c8e6c9;
    style B fill:#fff3cd;
    style C fill:#f0f4c3;
    style D fill:#e1f5ff;
    style E fill:#e1f5ff;
    style F fill:#f0f4c3;
    style G fill:#f0f4c3;
    style H fill:#d1c4e9;
    style I fill:#a5d6a7;
    style J fill:#ffccbc;
    style K fill:#ffccbc;
```
**Sources:**
* `app.py`
* `src/config/argument_config.py`
* `src/config/inference_config.py`
* `src/config/crop_config.py`

## Interface Layout

The Gradio interface is structured into several main sections:

1.  **Input Uploads:** For specifying source images/videos and driving videos/motion templates.
2.  **Cropping Options:** Controls for how source and driving inputs are cropped.
3.  **Animation Options:** General parameters for the animation process.
4.  **Animation Output:** Displays the generated animated video or image.
5.  **Retargeting and Editing Portraits:** Dedicated section for fine-grained control over facial expressions and pose.
6.  **Retargeting Video:** Dedicated section for video-to-video retargeting.

### Input Uploads

This section allows users to provide the necessary inputs for animation.

#### Source Input
Users can choose between a source image or a source video.
*   **Source Image:** Upload an image file. Examples are provided for quick testing.
    *   Gradio Component: `source_image_input` [app.py:138]()
    *   Examples: [app.py:140-152]()
*   **Source Video:** Upload a video file. Examples are provided.
    *   Gradio Component: `source_video_input` [app.py:156]()
    *   Examples: [app.py:158-168]()

#### Driving Input
Users can choose between a driving video, a driving image, or a pre-generated motion template (pickle file).
*   **Driving Video:** Upload a video file to drive the animation. Examples are provided.
    *   Gradio Component: `driving_video_input` [app.py:184]()
    *   Examples: [app.py:186-196]()
*   **Driving Image:** Upload an image file to drive the animation. Examples are provided.
    *   Gradio Component: `driving_image_input` [app.py:199]()
    *   Examples: [app.py:201-211]()
*   **Driving Pickle:** Upload a `.pkl` file containing a motion template. Examples are provided.
    *   Gradio Component: `driving_video_pickle_input` [app.py:214]()
    *   Examples: [app.py:216-226]()

### Cropping Options

These options control the face detection and cropping behavior for both source and driving inputs.

#### Source Cropping
*   `flag_do_crop_input`: Whether to perform cropping on the source. [app.py:175]() (Corresponds to `ArgumentConfig.flag_do_crop` [src/config/argument_config.py:32]())
*   `scale`: Scaling factor for source cropping. [app.py:176]() (Corresponds to `ArgumentConfig.scale` [src/config/argument_config.py:40]())
*   `vx_ratio`: X-axis adjustment for source cropping. [app.py:177]() (Corresponds to `ArgumentConfig.vx_ratio` [src/config/argument_config.py:41]())
*   `vy_ratio`: Y-axis adjustment for source cropping. [app.py:178]() (Corresponds to `ArgumentConfig.vy_ratio` [src/config/argument_config.py:42]())

#### Driving Cropping
*   `flag_crop_driving_video_input`: Whether to perform cropping on the driving video. [app.py:236]() (Corresponds to `ArgumentConfig.flag_crop_driving_video` [src/config/argument_config.py:22]())
*   `scale_crop_driving_video`: Scaling factor for driving video cropping. [app.py:237]() (Corresponds to `ArgumentConfig.scale_crop_driving_video` [src/config/argument_config.py:47]())
*   `vx_ratio_crop_driving_video`: X-axis adjustment for driving video cropping. [app.py:238]() (Corresponds to `ArgumentConfig.vx_ratio_crop_driving_video` [src/config/argument_config.py:48]())
*   `vy_ratio_crop_driving_video`: Y-axis adjustment for driving video cropping. [app.py:239]() (Corresponds to `ArgumentConfig.vy_ratio_crop_driving_video` [src/config/argument_config.py:49]())

### Animation Options

These parameters control the overall animation behavior.

*   `flag_normalize_lip`: Whether to normalize the lip to a closed state before animation. [app.py:244]() (Corresponds to `ArgumentConfig.flag_normalize_lip` [src/config/argument_config.py:25]())
*   `flag_relative_input`: Whether to use relative motion. [app.py:245]() (Corresponds to `ArgumentConfig.flag_relative_motion` [src/config/argument_config.py:30]())
*   `flag_remap_input`: Whether to paste-back the animated face onto the original image space. [app.py:246]() (Corresponds to `ArgumentConfig.flag_pasteback` [src/config/argument_config.py:31]())
*   `flag_stitching_input`: Whether to use stitching. Recommended for small head movements. [app.py:247]() (Corresponds to `ArgumentConfig.flag_stitching` [src/config/argument_config.py:29]())
*   `animation_region`: Specifies the region where animation is performed (expression, pose, lip, eyes, or all). [app.py:248]() (Corresponds to `ArgumentConfig.animation_region` [src/config/argument_config.py:37]())
*   `driving_option_input`: Determines how driving motion is adapted. "expression-friendly" is suitable for human images. [app.py:249]() (Corresponds to `ArgumentConfig.driving_option` [src/config/argument_config.py:33]())
*   `driving_multiplier`: Multiplier for driving motion, used with "expression-friendly" option. [app.py:250]() (Corresponds to `ArgumentConfig.driving_multiplier` [src/config/argument_config.py:34]())
*   `driving_smooth_observation_variance`: Smoothness strength for animated video (video-to-video mode). [app.py:251]() (Corresponds to `ArgumentConfig.driving_smooth_observation_variance` [src/config/argument_config.py:35]())

### Animation Output

The results of the animation process are displayed here.

*   `output_video_i2v`: The animated video in the original image space. [app.py:258]()
*   `output_video_concat_i2v`: The animated video, potentially concatenated with source/driving frames. [app.py:260]()
*   `output_image_i2i`: The animated image in the original image space (for image-to-image animation). [app.py:262]()
*   `output_image_concat_i2i`: The animated image, potentially concatenated. [app.py:264]()

### Retargeting and Editing Portraits

This section provides fine-grained control over facial features for static image retargeting.

#### Controls
*   `retargeting_source_scale`: Cropping scale for the source image in retargeting. [app.py:98]()
*   `flag_do_crop_input_retargeting_image`: Whether to crop the source image for retargeting. [app.py:311]()
*   `flag_stitching_retargeting_input`: Whether to apply stitching during retargeting. [app.py:312]()
*   `eye_retargeting_slider`: Adjusts the target eyes-open ratio. [app.py:102]()
*   `lip_retargeting_slider`: Adjusts the target lip-open ratio. [app.py:103]()
*   **Facial Movement Sliders:**
    *   `head_pitch_slider`: Controls relative head pitch. [app.py:105]()
    *   `head_yaw_slider`: Controls relative head yaw. [app.py:106]()
    *   `head_roll_slider`: Controls relative head roll. [app.py:107]()
    *   `mov_x`: X-axis movement. [app.py:108]()
    *   `mov_y`: Y-axis movement. [app.py:109]()
    *   `mov_z`: Z-axis movement (zoom). [app.py:110]()
*   **Facial Expression Sliders:**
    *   `lip_variation_zero`: Controls pouting. [app.py:111]()
    *   `lip_variation_one`: Controls pursing. [app.py:112]()
    *   `lip_variation_two`: Controls grinning. [app.py:113]()
    *   `lip_variation_three`: Controls lip opening/closing. [app.py:114]()
    *   `smile`: Controls smile intensity. [app.py:115]()
    *   `wink`: Controls wink intensity. [app.py:116]()
    *   `eyebrow`: Controls eyebrow movement. [app.py:117]()
    *   `eyeball_direction_x`: Controls horizontal eye gaze. [app.py:118]()
    *   `eyeball_direction_y`: Controls vertical eye gaze. [app.py:119]()

#### Input/Output
*   `retargeting_input_image`: Input image for retargeting. [app.py:120]()
*   `retargeting_output_image`: Retargeted image (cropped face). [app.py:124]()
*   `retargeting_output_image_paste_back`: Retargeted image (pasted back onto original background). [app.py:125]()

### Retargeting Video

This section allows for video-to-video retargeting, primarily focusing on lip synchronization.

#### Controls
*   `video_lip_retargeting_slider`: Adjusts the target lip-open ratio for video. [app.py:104]()
*   `video_retargeting_source_scale`: Cropping scale for the source video in retargeting. [app.py:99]()
*   `driving_smooth_observation_variance_retargeting`: Motion smoothing strength for video retargeting. [app.py:100]()
*   `video_retargeting_silence`: Checkbox to keep the lip silent. [app.py:101]()
*   `flag_do_crop_input_retargeting_video`: Whether to crop the source video for retargeting. [app.py:390]()

#### Input/Output
*   `retargeting_input_video`: Input video for retargeting. [app.py:121]()
*   `output_video`: Retargeted video (cropped face). [app.py:126]()
*   `output_video_paste_back`: Retargeted video (pasted back onto original background). [app.py:127]()

## Core Functionality

The Gradio UI interacts with the `GradioPipeline` class [src/gradio_pipeline.py]() to perform the actual animation and retargeting.

### Animation Process

When the "🚀 Animate" button [app.py:255]() is clicked, the `gpu_wrapped_execute_video` function [app.py:59]() is called. This function, in turn, invokes the `GradioPipeline.execute_video` method, passing all relevant input and animation parameters.

```mermaid
graph TD
    A[User clicks "🚀 Animate"] --> B[app.py:431: process_button_animation.click];
    B --> C[app.py:59: gpu_wrapped_execute_video];
    C --> D[GradioPipeline.execute_video];
    D --> E[LivePortraitPipeline.execute(ArgumentConfig)];
    E --> F[Animated Video/Image Output];

    style A fill:#c8e6c9;
    style B fill:#fff3cd;
    style C fill:#e1f5ff;
    style D fill:#d1c4e9;
    style E fill:#ffccbc;
    style F fill:#a5d6a7;
```
**Sources:**
* `app.py`
* `src/gradio_pipeline.py`
* `src/config/argument_config.py`
* `src/utils/video.py`

### Image Retargeting

Adjusting any of the facial movement or expression sliders in the "Retargeting and Editing Portraits" section triggers the `gpu_wrapped_execute_image_retargeting` function [app.py:62](), which calls `GradioPipeline.execute_image_retargeting`. This allows for real-time preview of facial edits on a static image.

```mermaid
graph TD
    A[User adjusts slider in "Retargeting and Editing Portraits"] --> B[app.py:471: slider.change];
    B --> C[app.py:62: gpu_wrapped_execute_image_retargeting];
    C --> D[GradioPipeline.execute_image_retargeting];
    D --> E[LivePortraitPipeline.execute_image_retargeting];
    E --> F[Retargeted Image Output];

    style A fill:#c8e6c9;
    style B fill:#fff3cd;
    style C fill:#e1f5ff;
    style D fill:#d1c4e9;
    style E fill:#ffccbc;
    style F fill:#a5d6a7;
```
**Sources:**
* `app.py`
* `src/gradio_pipeline.py`

### Video Retargeting

Clicking the "🚗 Retargeting Video" button [app.py:396]() in the "Retargeting Video" section triggers the `gpu_wrapped_execute_video_retargeting` function [app.py:65](), which calls `GradioPipeline.execute_video_retargeting`. This applies lip retargeting and other video-specific controls to the source video.

```mermaid
graph TD
    A[User clicks "🚗 Retargeting Video"] --> B[app.py:483: process_button_retargeting_video.click];
    B --> C[app.py:65: gpu_wrapped_execute_video_retargeting];
    C --> D[GradioPipeline.execute_video_retargeting];
    D --> E[LivePortraitPipeline.execute_video_retargeting];
    E --> F[Retargeted Video Output];

    style A fill:#c8e6c9;
    style B fill:#fff3cd;
    style C fill:#e1f5ff;
    style D fill:#d1c4e9;
    style E fill:#ffccbc;
    style F fill:#a5d6a7;
```
**Sources:**
* `app.py`
* `src/gradio_pipeline.py`

## Configuration Parameters

Many of the UI controls directly map to fields within the `ArgumentConfig` dataclass [src/config/argument_config.py](). This ensures a consistent parameter handling mechanism across both the Gradio UI and the command-line interface. The `partial_fields` utility function [app.py:19-20]() is used to extract relevant parameters for `InferenceConfig` and `CropConfig` from the main `ArgumentConfig`.

## Examples

The Gradio UI provides several pre-configured examples for both "Portrait Animation" (image-to-video) and "Portrait Video Editing" (video-to-video) to demonstrate its capabilities. These examples automatically populate the input fields and set recommended animation parameters.
*   Image-to-Video Examples: `data_examples_i2v` [app.py:79-86]()
*   Video-to-Video Examples: `data_examples_v2v` [app.py:87-94]()

## Utility Functions

The `app.py` script utilizes several helper functions:
*   `partial_fields`: A utility to create partial configurations for `InferenceConfig` and `CropConfig` from the main `ArgumentConfig`. [app.py:19-20]()
*   `fast_check_ffmpeg`: Verifies if FFmpeg is installed, which is crucial for video processing. [app.py:23-28]()
*   `gpu_wrapped_execute_video`, `gpu_wrapped_execute_image_retargeting`, `gpu_wrapped_execute_video_retargeting`: Wrapper functions to ensure GPU operations are handled correctly within the Gradio environment. [app.py:59-68]()
*   `reset_sliders`: Resets all retargeting sliders to their default values. [app.py:71-73]()
*   `load_description`: Loads Markdown content for UI descriptions from `assets/gradio/`. [src/utils/helper.py]()

## Launching the UI

The Gradio UI can be launched using the `demo.launch()` method [app.py:489-492](). It supports configurable server port, sharing options, and server name, which are derived from the `ArgumentConfig` [src/config/argument_config.py:52-54]().

## Changelog References

Recent updates have introduced new features to the Gradio UI, such as portrait pose editing. For example, the `head_pitch_slider`, `head_yaw_slider`, and `head_roll_slider` were added to allow users to adjust the pose of the source portrait.
**Sources:**
* [assets/docs/changelog/2024-07-24.md]()
* [assets/docs/editing-portrait-2024-08-06.jpg]()

---

# Page: Animal Portrait Gradio UI

# Animal Portrait Gradio UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app_animals.py](app_animals.py)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference_animals.py](inference_animals.py)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the Gradio-based web interface for animating animal portraits within the LivePortrait system. It covers how to launch the UI, its interactive components, and the specific functionalities it exposes for animal subjects. For information on the command-line interface for animal portrait animation, refer to [2.2](). For the human portrait Gradio UI, see [3.1]().

## Overview

The Animal Portrait Gradio UI provides a user-friendly graphical interface for animating static animal portrait images or videos using a driving video or motion template. It leverages the `LivePortraitPipelineAnimal` for core animation logic, which is specialized for animal subjects.

## Launching the UI

The Animal Portrait Gradio UI is launched using the `app_animals.py` script.

To start the UI, execute the following command in your terminal:

```bash
python app_animals.py
```

This command initiates a Gradio server, typically accessible via a local URL (e.g., `http://127.0.0.1:8890`).

Optional arguments can be provided to customize the server behavior:
*   `--server_port`: Specifies the port number for the Gradio server.
*   `--share`: Makes the server publicly accessible via a Gradio share link.
*   `--server_name`: Sets the server's hostname. Use `"0.0.0.0"` to make it accessible from other devices on the local network.

Example with custom port and sharing:
```bash
python app_animals.py --server_port 8889 --share --server_name "0.0.0.0"
```

The UI is primarily tested on Linux systems with NVIDIA GPUs due to the dependencies required for animal keypoint detection [readme.md:181-182]().

Sources: [app_animals.py:6-42](), [readme.md:235-242]()

## UI Components and Functionality

The Gradio interface for animal portrait animation is structured into several sections, allowing users to upload source images, driving inputs, and configure animation parameters.

### UI Structure
```mermaid
graph TD
    subgraph "Animal Portrait Gradio UI (app_animals.py)"
        A[gr.HTML(title_md)]
        B[gr.Markdown(gradio_description_upload_animal.md)]
        C["Source Animal Image (gr.Image)"]
        D["Cropping Options for Source Image (gr.Accordion)"]
        E["Driving Input (gr.Tabs)"]
        F["Animation Options (gr.Accordion)"]
        G["Animate Button (gr.Button)"]
        H["Output Videos (gr.Row)"]
        I["Clear Button (gr.ClearButton)"]
        J["Examples (gr.Markdown)"]
        K["Driving Pickle Examples (gr.Examples)"]
        L["Driving Video Examples (gr.Examples)"]
    end

    C --> D
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    J --> L

    E -- "Tab 1: Driving Pickle" --> E1["Driving Pickle (gr.File)"]
    E -- "Tab 2: Driving Video" --> E2["Driving Video (gr.Video)"]
    E -- "Cropping Options for Driving Video" --> E3["Cropping Options (gr.Row)"]

    style C fill:#e1f5ff
    style D fill:#e1f5ff
    style E1 fill:#fff3cd
    style E2 fill:#fff3cd
    style E3 fill:#fff3cd
    style F fill:#c8e6c9
    style G fill:#a5d6a7
    style H fill:#d1c4e9
    style I fill:#ffccbc
    style K fill:#e0f2f1
    style L fill:#e0f2f1
```
**Diagram: Animal Portrait Gradio UI Structure**

Sources: [app_animals.py:85-220]()

### Input Sections

#### Source Animal Image
This section allows users to upload the static image of the animal to be animated.
*   **Component**: `gr.Image(type="filepath")` [app_animals.py:92]()
*   **Examples**: Pre-configured examples of animal images are provided for quick testing [app_animals.py:93-105]().

#### Cropping Options for Source Image
These controls adjust how the animal's face is detected and cropped from the source image.
*   `flag_do_crop_input`: A checkbox to enable or disable cropping of the source image. Default is `True`.
*   `scale`: A numerical input to adjust the scaling factor for cropping. A larger value results in a smaller cropped face area. Default is `2.3`.
*   `vx_ratio`: A numerical input to adjust the horizontal offset of the cropped face. Default is `0.0`.
*   `vy_ratio`: A numerical input to adjust the vertical offset of the cropped face. Default is `-0.125`.

Sources: [app_animals.py:110-115]()

#### Driving Input
This section provides two options for specifying the driving motion:

##### Driving Pickle
*   **Component**: `gr.File()` [app_animals.py:121]()
*   Allows uploading a pre-generated motion template in `.pkl` format. Motion templates can speed up inference and protect privacy [readme.md:216-220]().
*   **Examples**: Several `.pkl` motion templates are provided [app_animals.py:122-134]().

##### Driving Video
*   **Component**: `gr.Video()` [app_animals.py:138]()
*   Allows uploading a video to drive the animation.
*   **Examples**: Several example driving videos are provided [app_animals.py:139-149]().

#### Cropping Options for Driving Video
These controls are similar to the source image cropping options but apply specifically to the driving video if one is provided.
*   `flag_crop_driving_video_input`: A checkbox to enable or disable cropping of the driving video. Default is `False`.
*   `scale_crop_driving_video`: Scaling factor for cropping the driving video. Default is `2.2`.
*   `vx_ratio_crop_driving_video`: Horizontal offset for driving video cropping. Default is `0.0`.
*   `vy_ratio_crop_driving_video`: Vertical offset for driving video cropping. Default is `-0.1`.

Sources: [app_animals.py:156-160]()

### Animation Options

This section contains parameters that control the animation process itself.
*   `flag_stitching`: A checkbox to enable or disable stitching. For animal mode, stitching is generally **not recommended** due to technical issues and should be set to `False` [app_animals.py:164](), [assets/docs/changelog/2024-08-02.md:21]().
*   `flag_remap_input`: A checkbox to enable or disable paste-back. Similar to stitching, paste-back is **not recommended** for animal mode [app_animals.py:165](), [assets/docs/changelog/2024-08-02.md:21]().
*   `driving_multiplier`: A numerical input to adjust the intensity of the driving motion. Default is `1.0`, with a range from `0.0` to `2.0`.

Sources: [app_animals.py:163-166]()

### Output and Control

*   **Animate Button**: Triggers the animation process using the selected inputs and parameters [app_animals.py:170]().
*   **Output Videos**: Displays the generated animated videos.
    *   `output_video_i2v`: The animated video in the cropped image space.
    *   `output_video_concat_i2v`: The animated video, potentially with concatenated inputs.
    *   `output_video_i2v_gif`: The animated output as a GIF in the cropped image space.
*   **Clear Button**: Resets all input fields and clears the output displays [app_animals.py:182]().

Sources: [app_animals.py:78-83](), [app_animals.py:170-182]()

## Backend Integration

The Gradio UI (`app_animals.py`) interacts with the core LivePortrait system through the `GradioPipelineAnimal` class [app_animals.py:47](). This class encapsulates the `LivePortraitPipelineAnimal` and handles the conversion of Gradio UI inputs into the `ArgumentConfig`, `InferenceConfig`, and `CropConfig` objects required by the pipeline.

```mermaid
graph TD
    subgraph "Gradio UI (app_animals.py)"
        UI_Inputs["User Inputs (Source Image, Driving Video/Pickle, Parameters)"]
        Animate_Button["'🚀 Animate' Button Click"]
    end

    subgraph "Gradio Backend"
        GradioPipelineAnimal_Instance["GradioPipelineAnimal Instance"]
        Execute_Video_Call["gradio_pipeline_animal.execute_video()"]
    end

    subgraph "Core LivePortrait System"
        ArgumentConfig_Obj["ArgumentConfig (from UI inputs)"]
        InferenceConfig_Obj["InferenceConfig (from UI inputs)"]
        CropConfig_Obj["CropConfig (from UI inputs)"]
        LivePortraitPipelineAnimal_Instance["LivePortraitPipelineAnimal Instance"]
        Pipeline_Execute["live_portrait_pipeline_animal.execute()"]
    end

    UI_Inputs --> Animate_Button
    Animate_Button --> Execute_Video_Call
    Execute_Video_Call --> GradioPipelineAnimal_Instance
    GradioPipelineAnimal_Instance -- "Parses UI inputs" --> ArgumentConfig_Obj
    GradioPipelineAnimal_Instance -- "Creates InferenceConfig" --> InferenceConfig_Obj
    GradioPipelineAnimal_Instance -- "Creates CropConfig" --> CropConfig_Obj
    ArgumentConfig_Obj --> Pipeline_Execute
    InferenceConfig_Obj --> LivePortraitPipelineAnimal_Instance
    CropConfig_Obj --> LivePortraitPipelineAnimal_Instance
    LivePortraitPipelineAnimal_Instance --> Pipeline_Execute
    Pipeline_Execute -- "Returns animated video/gif" --> UI_Outputs["Output Videos/GIFs"]
    UI_Outputs --> GradioPipelineAnimal_Instance
```
**Diagram: Gradio UI to Core Pipeline Data Flow**

The `partial_fields` function [app_animals.py:19-20]() is used to populate `InferenceConfig` and `CropConfig` objects from the `ArgumentConfig` derived from UI inputs.

Sources: [app_animals.py:44-51](), [src/config/argument_config.py](), [src/config/inference_config.py](), [src/config/crop_config.py]()

## Dependencies

The Animal Portrait Gradio UI relies on the following key dependencies:
*   **Gradio**: For building the web interface [app_animals.py:10]().
*   **FFmpeg/FFprobe**: For video processing tasks such as merging audio and video, and checking video properties [app_animals.py:35-42](), [src/utils/video.py:161-187]().
*   **X-Pose**: For animal keypoint detection, which is a critical component for animating animal subjects. This dependency requires specific CUDA versions and a custom OP build [readme.md:183-190](), [assets/docs/changelog/2024-08-02.md:24-34]().

Sources: [app_animals.py:10](), [app_animals.py:35-42](), [readme.md:183-190](), [assets/docs/changelog/2024-08-02.md:24-34]()

---

# Page: Core Animation Pipeline

# Core Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
- [src/utils/cropper.py](src/utils/cropper.py)

</details>



This document details the internal workings of the LivePortrait animation pipeline, focusing on the core components responsible for processing inputs, generating animated frames, and producing the final output. It covers the `LivePortraitPipeline` and `LivePortraitWrapper` classes, their interactions, and the flow of data during the animation process. For information on configuring these components, see [Configuration System](#5). For details on the specific implementations for human and animal subjects, refer to [LivePortraitPipeline (Human)](#4.1) and [LivePortraitPipelineAnimal and Wrapper](#4.3).

## Overview of the Animation Pipeline

The core animation pipeline orchestrates the entire process from raw input (source image/video and driving video/motion template) to the final animated output. It involves several stages: input loading, preprocessing (cropping and landmark detection), motion template generation, core inference (feature extraction, keypoint transformation, retargeting, stitching, warping, and decoding), and post-processing (pasting back, video concatenation, and audio merging).

The primary classes involved are:
*   `LivePortraitPipeline`: The high-level orchestrator that manages the overall flow.
*   `LivePortraitWrapper`: Encapsulates the neural network models and their inference logic.
*   `Cropper`: Handles face detection, landmark extraction, and image/video cropping.

The following diagram illustrates the high-level data flow and component interaction within the core animation pipeline.

```mermaid
graph TD
    subgraph "Input Stage"
        A[("Source Image/Video")]
        B[("Driving Video/Motion Template")]
    end

    subgraph "Preprocessing Stage"
        C["Cropper.crop_source_image/video"]
        D["Cropper.crop_driving_video"]
        E["LivePortraitPipeline.make_motion_template"]
    end

    subgraph "Core Inference Stage"
        F["LivePortraitWrapper.prepare_source/videos"]
        G["LivePortraitWrapper.extract_feature_3d<br/>(Appearance)"]
        H["LivePortraitWrapper.get_kp_info<br/>(Motion/Keypoints)"]
        I["LivePortraitWrapper.transform_keypoint<br/>(Pose/Exp/Scale)"]
        J["LivePortraitWrapper.retarget_eye"]
        K["LivePortraitWrapper.retarget_lip"]
        L["LivePortraitWrapper.stitching"]
        M["LivePortraitWrapper.warp_decode<br/>(Warping & Generation)"]
    end

    subgraph "Post-processing & Output Stage"
        N["LivePortraitWrapper.parse_output"]
        O["utils.crop.paste_back"]
        P["utils.video.concat_frames"]
        Q["utils.video.images2video"]
        R["utils.video.add_audio_to_video"]
        S[("Final Animated Output")]
    end

    A --> C
    B --> D
    D --> E

    C --> F
    D --> F
    E --> F

    F --> G
    F --> H

    H --> I
    I --> J
    J --> K
    K --> L

    G --> M
    L --> M

    M --> N
    N --> O
    O --> P
    O --> Q
    Q --> R

    R --> S
    P --> S
```
Sources:
* [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
* [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
* [src/utils/cropper.py](src/utils/cropper.py)

## LivePortraitPipeline Class

The `LivePortraitPipeline` class [src/live_portrait_pipeline.py:35-519]() is the central orchestrator for the animation process. It initializes the necessary components (`LivePortraitWrapper` and `Cropper`) and defines the `execute` method, which drives the entire animation sequence.

### Initialization

The `LivePortraitPipeline` is initialized with an `InferenceConfig` and a `CropConfig` object. These configuration objects dictate the behavior of the underlying models and preprocessing steps.

```python
class LivePortraitPipeline(object):
    def __init__(self, inference_cfg: InferenceConfig, crop_cfg: CropConfig):
        self.live_portrait_wrapper: LivePortraitWrapper = LivePortraitWrapper(inference_cfg=inference_cfg)
        self.cropper: Cropper = Cropper(crop_cfg=crop_cfg)
```
Sources:
* [src/live_portrait_pipeline.py:35-40]()

### `make_motion_template` Method

This method [src/live_portrait_pipeline.py:42-75]() is responsible for generating a motion template from a sequence of images. It extracts keypoint information, rotation, expression, scale, and translation for each frame using the `LivePortraitWrapper` and stores them along with eye and lip ratios. This template can then be saved and reused, avoiding redundant processing of driving videos and offering privacy benefits.

### `execute` Method

The `execute` method [src/live_portrait_pipeline.py:77-518]() is the main entry point for running the animation. It performs the following steps:

1.  **Load Source Input**: Loads the source image or video, resizing it to specified limits.
    *   If `args.source` is an image, it's loaded as a single frame.
    *   If `args.source` is a video, all frames are loaded.
    *   Relevant code: [src/live_portrait_pipeline.py:84-99]()

2.  **Process Driving Information**:
    *   **Motion Template Loading**: Checks if `args.driving` is a pre-existing motion template (`.pkl` file). If so, it loads the motion data directly.
        *   Relevant code: [src/live_portrait_pipeline.py:106-127]()
    *   **Driving Video Processing**: If `args.driving` is a video or image, it loads the frames and then uses the `Cropper` to extract landmarks and crop the driving frames.
        *   Relevant code: [src/live_portrait_pipeline.py:129-163]()
    *   **Motion Template Generation**: If a driving video is provided, a motion template is generated using `make_motion_template` and optionally saved for future use.
        *   Relevant code: [src/live_portrait_pipeline.py:144-172]()

3.  **Prepare for Pasteback**: If `flag_pasteback` is enabled in `InferenceConfig`, a mask is prepared for pasting the animated face back onto the original background.
    *   Relevant code: [src/live_portrait_pipeline.py:180-183]()

4.  **Process Source Information (for video input)**: If the source is a video, a source motion template is generated, similar to the driving video. This allows for relative motion calculations.
    *   Relevant code: [src/live_portrait_pipeline.py:192-240]()

5.  **Process Source Information (for image input)**: If the source is an image, it's cropped, and its keypoint information and appearance features are extracted once.
    *   Relevant code: [src/live_portrait_pipeline.py:242-268]()

6.  **Animation Loop**: Iterates through each frame to be animated.
    *   **Keypoint Transformation**: Calculates the transformed keypoints (`x_d_i_new`) based on the source keypoints (`x_s`), driving keypoints (`x_d_i_info`), and various animation parameters (relative motion, animation region, etc.).
        *   Relevant code: [src/live_portrait_pipeline.py:319-387]()
    *   **Retargeting and Stitching**: Applies eye retargeting, lip retargeting, and stitching based on the `InferenceConfig` flags. These operations adjust the keypoints to achieve desired facial expressions and seamless integration.
        *   Relevant code: [src/live_portrait_pipeline.py:398-438]()
    *   **Warping and Decoding**: The `LivePortraitWrapper.warp_decode` method uses the appearance features of the source and the transformed driving keypoints to generate the animated frame.
        *   Relevant code: [src/live_portrait_pipeline.py:439-440]()
    *   **Output Parsing**: The raw output from the generator is converted into an image format.
        *   Relevant code: [src/live_portrait_pipeline.py:441-442]()
    *   **Pasteback**: If enabled, the animated face is pasted back onto the original background.
        *   Relevant code: [src/live_portrait_pipeline.py:444-451]()

7.  **Output Generation**: The generated frames are assembled into a video or saved as an image.
    *   **Concatenated Output**: An optional concatenated video/image showing driving, source, and animated output side-by-side is generated.
        *   Relevant code: [src/live_portrait_pipeline.py:456-464]()
    *   **Final Output**: The animated frames are converted into a video (`.mp4`) or saved as an image (`.jpg`). Audio from the source or driving video is optionally merged.
        *   Relevant code: [src/live_portrait_pipeline.py:466-517]()

Sources:
* [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
* [src/config/inference_config.py](src/config/inference_config.py)
* [src/utils/cropper.py](src/utils/cropper.py)

## LivePortraitWrapper Class

The `LivePortraitWrapper` class [src/live_portrait_wrapper.py:22-335]() is responsible for loading and managing the core neural network models and providing methods for their inference. It acts as an interface between the `LivePortraitPipeline` and the deep learning models.

### Initialization

During initialization, `LivePortraitWrapper` loads the following models based on the provided `InferenceConfig`:
*   **Appearance Feature Extractor (F)**: Extracts 3D appearance features from the source image.
*   **Motion Extractor (M)**: Extracts implicit keypoint information (pose, expression, scale, translation) from an image.
*   **Warping Module (W)**: Warps the appearance features based on source and driving keypoints.
*   **SPADE Generator (G)**: Decodes the warped features into an animated image.
*   **Stitching and Retargeting Module (S)**: Handles stitching, eye retargeting, and lip retargeting.

Models are loaded to the specified device (CPU, CUDA, or MPS) and can be optionally compiled using `torch.compile` for performance optimization.

```python
class LivePortraitWrapper(object):
    def __init__(self, inference_cfg: InferenceConfig):
        # ... device setup ...
        # init F
        self.appearance_feature_extractor = load_model(inference_cfg.checkpoint_F, model_config, self.device, 'appearance_feature_extractor')
        # init M
        self.motion_extractor = load_model(inference_cfg.checkpoint_M, model_config, self.device, 'motion_extractor')
        # init W
        self.warping_module = load_model(inference_cfg.checkpoint_W, model_config, self.device, 'warping_module')
        # init G
        self.spade_generator = load_model(inference_cfg.checkpoint_G, model_config, self.device, 'spade_generator')
        # init S and R
        if inference_cfg.checkpoint_S is not None and osp.exists(inference_cfg.checkpoint_S):
            self.stitching_retargeting_module = load_model(inference_cfg.checkpoint_S, model_config, self.device, 'stitching_retargeting_module')
        else:
            self.stitching_retargeting_module = None
        # Optimize for inference
        if self.compile:
            torch._dynamo.config.suppress_errors = True
            self.warping_module = torch.compile(self.warping_module, mode='max-autotune')
            self.spade_generator = torch.compile(self.spade_generator, mode='max-autotune')
```
Sources:
* [src/live_portrait_wrapper.py:28-67]()
* [src/config/inference_config.py:20-27]()

### Core Methods

The `LivePortraitWrapper` provides several key methods that are called by the `LivePortraitPipeline`:

*   **`prepare_source(img: np.ndarray) -> torch.Tensor`**: [src/live_portrait_wrapper.py:83-102]()
    Converts a NumPy image array into a PyTorch tensor, resizes it to the model's input shape (256x256), normalizes pixel values, and moves it to the appropriate device.

*   **`prepare_videos(imgs) -> torch.Tensor`**: [src/live_portrait_wrapper.py:104-120]()
    Similar to `prepare_source`, but handles a list or array of images (video frames), preparing them for batch processing.

*   **`extract_feature_3d(x: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:122-129]()
    Passes the prepared source image tensor `x` through the appearance feature extractor (F) to obtain 3D appearance features.

*   **`get_kp_info(x: torch.Tensor, **kwargs) -> dict`**: [src/live_portrait_wrapper.py:131-155]()
    Passes an image tensor `x` through the motion extractor (M) to obtain implicit keypoint information, including pitch, yaw, roll, translation (t), expression (exp), scale, and keypoints (kp). It refines the pose information into degrees and reshapes keypoints.

*   **`transform_keypoint(kp_info: dict)`**: [src/live_portrait_wrapper.py:184-212]()
    Transforms the implicit keypoints using the extracted pose (rotation matrix), expression deformation, scale, and translation. This step calculates `s * (R * x_c,s + exp) + t` as described in the paper.

*   **`retarget_eye(kp_source: torch.Tensor, eye_close_ratio: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:214-225]()
    Uses the stitching and retargeting module (S) to calculate a delta for eye movement based on source keypoints and eye closure ratio.

*   **`retarget_lip(kp_source: torch.Tensor, lip_close_ratio: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:227-238]()
    Similar to `retarget_eye`, but calculates a delta for lip movement based on source keypoints and lip closure ratio.

*   **`stitching(kp_source: torch.Tensor, kp_driving: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:253-275]()
    Applies the stitching component of the stitching and retargeting module (S) to blend the source and driving keypoints, ensuring a seamless transition.

*   **`warp_decode(feature_3d: torch.Tensor, kp_source: torch.Tensor, kp_driving: torch.Tensor) -> torch.Tensor`**: [src/live_portrait_wrapper.py:277-298]()
    This is a critical step where the appearance features (`feature_3d`) are warped using the `warping_module` based on the source and driving keypoints. The warped features are then passed to the `spade_generator` to produce the final animated image.

*   **`parse_output(out: torch.Tensor) -> np.ndarray`**: [src/live_portrait_wrapper.py:300-308]()
    Converts the raw PyTorch tensor output from the generator back into a NumPy image array, clips pixel values, and converts to `uint8` format.

*   **`calc_ratio(lmk_lst)`**: [src/live_portrait_wrapper.py:310-318]()
    Calculates eye and lip closure ratios from a list of landmarks.

*   **`calc_combined_eye_ratio(c_d_eyes_i, source_lmk)`**: [src/live_portrait_wrapper.py:320-326]()
    Combines source and driving eye ratios for retargeting.

*   **`calc_combined_lip_ratio(c_d_lip_i, source_lmk)`**: [src/live_portrait_wrapper.py:328-334]()
    Combines source and driving lip ratios for retargeting.

Sources:
* [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
* [src/config/inference_config.py](src/config/inference_config.py)
* [speed.py](speed.py)

## Cropper Module

The `Cropper` class [src/utils/cropper.py:41-311]() is responsible for detecting faces/subjects, extracting landmarks, and cropping images or video frames to prepare them for the core animation models. It supports both human and animal subjects.

### Initialization

The `Cropper` is initialized with a `CropConfig` object and determines the appropriate face/landmark detection models based on the `image_type` (human or animal).

*   **Face Detection**: Uses `FaceAnalysisDIY` (an InsightFace wrapper) for human face detection.
*   **Human Landmark Detection**: Uses `HumanLandmark` for 106-point human landmark detection.
*   **Animal Landmark Detection**: If `image_type` is "animal_face", it initializes `XPoseRunner` for animal keypoint detection.

```python
class Cropper(object):
    def __init__(self, **kwargs) -> None:
        self.crop_cfg: CropConfig = kwargs.get("crop_cfg", None)
        self.image_type = kwargs.get("image_type", 'human_face')
        # ... device setup ...
        self.face_analysis_wrapper = FaceAnalysisDIY(...) # for face detection
        self.human_landmark_runner = HumanLandmark(...) # for human landmarks
        if self.image_type == "animal_face":
            from .animal_landmark_runner import XPoseRunner as AnimalLandmarkRunner
            self.animal_landmark_runner = AnimalLandmarkRunner(...) # for animal landmarks
```
Sources:
* [src/utils/cropper.py:41-87]()

### Core Methods

*   **`crop_source_image(img_rgb_: np.ndarray, crop_cfg: CropConfig)`**: [src/utils/cropper.py:93-151]()
    Detects a face in a single source image, extracts landmarks (106 for human, N for animal), and crops the image based on these landmarks and `crop_cfg` parameters. It also resizes the cropped image to 256x256 for network input.

*   **`crop_source_video(source_rgb_lst, crop_cfg: CropConfig, **kwargs)`**: [src/utils/cropper.py:172-223]()
    Processes a list of source video frames. It performs face detection and landmark extraction for the first frame, then tracks landmarks in subsequent frames. Each frame is cropped, and the cropped frames and landmarks are returned.

*   **`crop_driving_video(driving_rgb_lst, **kwargs)`**: [src/utils/cropper.py:225-283]()
    Processes a list of driving video frames. Similar to `crop_source_video`, it detects and tracks landmarks. However, for driving videos, it calculates a "global bbox" by averaging bounding boxes across frames to ensure consistent cropping throughout the video.

*   **`calc_lmks_from_cropped_video(driving_rgb_crop_lst, **kwargs)`**: [src/utils/cropper.py:285-311]()
    Given an already cropped video (e.g., from a square driving video), this method extracts landmarks for each frame without performing additional cropping.

Sources:
* [src/utils/cropper.py](src/utils/cropper.py)
* [src/config/crop_config.py](src/config/crop_config.py)

---

# Page: LivePortraitPipeline (Human)

# LivePortraitPipeline (Human)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speed.py](speed.py)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)
- [src/utils/cropper.py](src/utils/cropper.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the `LivePortraitPipeline` class, which orchestrates the entire human portrait animation process within the LivePortrait system. It covers the initialization of the pipeline, the flow of the `execute` method, and how it integrates various sub-components for tasks such as input processing, motion template generation, feature extraction, keypoint transformation, retargeting, stitching, and final video output.

For information on the configuration system, see [Configuration System](#5). For details on the `LivePortraitWrapper` (Human) which handles model inference, see [LivePortraitWrapper (Human)](#4.2). For the animal-specific pipeline, see [LivePortraitPipelineAnimal and Wrapper](#4.3).

## 1. Overview of `LivePortraitPipeline`

The `LivePortraitPipeline` class [src/live_portrait_pipeline.py:35-40]() is responsible for coordinating the various stages of human portrait animation. It acts as the central control unit, taking user arguments, preparing inputs, invoking the core LivePortrait models via `LivePortraitWrapper`, and handling post-processing to generate the final animated output.

### 1.1. Initialization

The `LivePortraitPipeline` is initialized with an `InferenceConfig` and a `CropConfig` object. These configuration objects dictate the behavior of the underlying `LivePortraitWrapper` and `Cropper` components, respectively.

```python
class LivePortraitPipeline(object):
    def __init__(self, inference_cfg: InferenceConfig, crop_cfg: CropConfig):
        self.live_portrait_wrapper: LivePortraitWrapper = LivePortraitWrapper(inference_cfg=inference_cfg)
        self.cropper: Cropper = Cropper(crop_cfg=crop_cfg)
```

Sources:
* [src/live_portrait_pipeline.py:35-40]()
* [src/live_portrait_wrapper.py]()
* [src/utils/cropper.py]()
* [src/config/inference_config.py]()
* [src/config/crop_config.py]()

## 2. `execute` Method Flow

The `execute` method [src/live_portrait_pipeline.py:77-519]() is the primary entry point for running the animation. It takes an `ArgumentConfig` object, which encapsulates all user-provided parameters. The method proceeds through several distinct stages:

### 2.1. Input Loading and Preprocessing

This stage handles loading the source image/video and driving video/template, and performs initial cropping and resizing.

**Diagram: Input Loading and Preprocessing**
```mermaid
graph TD
    A[ArgumentConfig] --> B{Is Source an Image?};
    B -- Yes --> C[load_image_rgb(args.source)];
    B -- No --> D[load_video(args.source)];
    C --> E[resize_to_limit];
    D --> E;
    E --> F[source_rgb_lst];

    A --> G{Is Driving a Template?};
    G -- Yes --> H[load(args.driving)<br/>(Driving Template)];
    G -- No --> I{Is Driving a Video?};
    I -- Yes --> J[load_video(args.driving)];
    I -- No --> K[load_image_rgb(args.driving)];
    J --> L[driving_rgb_lst];
    K --> L;

    L --> M{Crop Driving Video?};
    M -- Yes --> N[cropper.crop_driving_video];
    M -- No --> O[cropper.calc_lmks_from_cropped_video];
    N --> P[driving_rgb_crop_256x256_lst];
    O --> P;
    P --> Q[live_portrait_wrapper.calc_ratio];
    Q --> R[driving_template_dct];
    R --> S[make_motion_template];
    S --> T[dump(wfp_template, driving_template_dct)];

    F --> U{Is Source a Video?};
    U -- Yes --> V[cropper.crop_source_video];
    U -- No --> W[cropper.crop_source_image];
    V --> X[img_crop_256x256_lst];
    W --> Y[img_crop_256x256];
```
Sources:
* [src/live_portrait_pipeline.py:83-173]()
* `is_image()` [src/live_portrait_pipeline.py:30]()
* `is_video()` [src/live_portrait_pipeline.py:30]()
* `load_image_rgb()` [src/live_portrait_pipeline.py:23]()
* `resize_to_limit()` [src/live_portrait_pipeline.py:23]()
* `load_video()` [src/live_portrait_pipeline.py:23]()
* `is_template()` [src/live_portrait_pipeline.py:30]()
* `load()` [src/live_portrait_pipeline.py:23]()
* `Cropper.crop_driving_video()` [src/utils/cropper.py:225-283]()
* `Cropper.calc_lmks_from_cropped_video()` [src/utils/cropper.py:285-311]()
* `LivePortraitWrapper.calc_ratio()` [src/live_portrait_wrapper.py:310-318]()
* `make_motion_template()` [src/live_portrait_pipeline.py:41-75]()
* `dump()` [src/live_portrait_pipeline.py:23]()
* `Cropper.crop_source_video()` [src/utils/cropper.py:172-223]()
* `Cropper.crop_source_image()` [src/utils/cropper.py:93-151]()

### 2.2. Motion Template Generation

If the driving input is a video, a motion template is generated. This involves extracting keypoint information and other motion parameters for each frame of the driving video. This template can then be saved and reused, avoiding re-processing the driving video.

The `make_motion_template` method [src/live_portrait_pipeline.py:41-75]() iterates through the driving video frames, extracts keypoint information using `LivePortraitWrapper.get_kp_info()` [src/live_portrait_wrapper.py:131-155](), transforms keypoints using `LivePortraitWrapper.transform_keypoint()` [src/live_portrait_wrapper.py:184-212](), and calculates rotation matrices. The collected data (scale, rotation, expression, translation, keypoints, transformed keypoints, eye/lip ratios) is stored in a dictionary and returned.

Sources:
* [src/live_portrait_pipeline.py:41-75]()
* `LivePortraitWrapper.get_kp_info()` [src/live_portrait_wrapper.py:131-155]()
* `LivePortraitWrapper.transform_keypoint()` [src/live_portrait_wrapper.py:184-212]()
* `get_rotation_matrix()` [src/utils/camera.py]()

### 2.3. Animation Loop

The core animation logic resides within a loop that processes each frame. This loop handles both source image and source video inputs, applying motion from the driving input.

**Diagram: Animation Loop (Simplified)**
```mermaid
graph TD
    A[Start Animation Loop (i = 0 to n_frames-1)] --> B{Is Source a Video?};
    B -- Yes --> C[Process Source Video Frame (i)];
    B -- No --> D[Process Source Image (Once)];

    C --> E[Extract x_s_info, I_s, f_s];
    D --> F[Extract I_s, x_s_info, f_s, x_c_s, R_s, x_s];

    E & F --> G[Determine x_d_i_info (driving motion)];
    G --> H[Calculate R_new, delta_new, scale_new, t_new based on animation_region and relative_motion];
    H --> I[x_d_i_new = scale_new * (x_c_s @ R_new + delta_new) + t_new];

    I --> J{Apply Retargeting/Stitching?};
    J -- Yes --> K[live_portrait_wrapper.retarget_eye / retarget_lip / stitching];
    J -- No --> L[Directly use x_d_i_new];

    K & L --> M[x_d_i_new = x_s + (x_d_i_new - x_s) * driving_multiplier];
    M --> N[out = live_portrait_wrapper.warp_decode(f_s, x_s, x_d_i_new)];
    N --> O[I_p_i = live_portrait_wrapper.parse_output(out['out'])];
    O --> P[Append I_p_i to I_p_lst];
    P --> Q{Paste Back Enabled?};
    Q -- Yes --> R[paste_back(I_p_i, ...)];
    R --> S[Append I_p_pstbk to I_p_pstbk_lst];
    S --> A;
    Q -- No --> A;
    A --> T[End Loop];
```

Key operations within the loop include:
*   **Source Information Extraction**: Depending on whether the source is an image or a video, the relevant appearance features (`f_s`) and keypoint information (`x_s_info`, `x_s`, `x_c_s`, `R_s`) are extracted or retrieved from the pre-computed source template.
*   **Driving Motion Application**: The driving motion (`x_d_i_info`) for the current frame is retrieved from the driving template.
*   **Keypoint Transformation**: The source keypoints are transformed based on the driving motion, considering relative motion, animation region (expression, pose, lip, eyes, or all), and various multipliers. This involves calculating `R_new`, `delta_new`, `scale_new`, and `t_new`.
*   **Retargeting and Stitching**:
    *   **Lip Normalization**: If `flag_normalize_lip` is enabled, the lip-open scalar is adjusted to a closed state before animation.
    *   **Eye Retargeting**: If `flag_eye_retargeting` is enabled, the eye-open ratio of the driving frame is transferred to the source. This uses `LivePortraitWrapper.retarget_eye()` [src/live_portrait_wrapper.py:214-225]().
    *   **Lip Retargeting**: If `flag_lip_retargeting` is enabled, the lip-open ratio of the driving frame is transferred to the source. This uses `LivePortraitWrapper.retarget_lip()` [src/live_portrait_wrapper.py:227-238]().
    *   **Stitching**: If `flag_stitching` is enabled, `LivePortraitWrapper.stitching()` [src/live_portrait_wrapper.py:253-274]() is applied to seamlessly blend the animated face with the source.
*   **Warping and Decoding**: The transformed keypoints (`x_d_i_new`), source appearance features (`f_s`), and source keypoints (`x_s`) are fed into `LivePortraitWrapper.warp_decode()` [src/live_portrait_wrapper.py:276-298]() to generate the animated image.
*   **Output Parsing**: The raw output from the generator is parsed into a standard image format using `LivePortraitWrapper.parse_output()` [src/live_portrait_wrapper.py:300-308]().
*   **Paste Back**: If `flag_pasteback` is enabled, the animated face is pasted back onto the original background using `paste_back()` [src/utils/crop.py]().

Sources:
* [src/live_portrait_pipeline.py:273-450]()
* `LivePortraitWrapper.retarget_eye()` [src/live_portrait_wrapper.py:214-225]()
* `LivePortraitWrapper.retarget_lip()` [src/live_portrait_wrapper.py:227-238]()
* `LivePortraitWrapper.stitching()` [src/live_portrait_wrapper.py:253-274]()
* `LivePortraitWrapper.warp_decode()` [src/live_portrait_wrapper.py:276-298]()
* `LivePortraitWrapper.parse_output()` [src/live_portrait_wrapper.py:300-308]()
* `prepare_paste_back()` [src/utils/crop.py]()
* `paste_back()` [src/utils/crop.py]()

### 2.4. Output Generation

After the animation loop completes, the generated frames are assembled into the final output video(s) or image(s). This includes options for concatenating frames (driving, source, animated), adding audio, and saving motion templates.

**Diagram: Output Generation**
```mermaid
graph TD
    A[I_p_lst (Animated Frames)] --> B[concat_frames(driving_rgb_crop_256x256_lst, img_crop_256x256_lst, I_p_lst)];
    B --> C[frames_concatenated];

    C --> D{Is Driving a Video or Source a Video?};
    D -- Yes --> E[images2video(frames_concatenated, wfp_concat)];
    E --> F{Has Audio Stream?};
    F -- Yes --> G[add_audio_to_video(wfp_concat, audio_source, wfp_concat_with_audio)];
    G --> H[Replace wfp_concat_with_audio with wfp_concat];

    D -- Yes --> I{Paste Back List Populated?};
    I -- Yes --> J[images2video(I_p_pstbk_lst, wfp)];
    I -- No --> K[images2video(I_p_lst, wfp)];
    J & K --> L{Has Audio Stream?};
    L -- Yes --> M[add_audio_to_video(wfp, audio_source, wfp_with_audio)];
    M --> N[Replace wfp_with_audio with wfp];

    D -- No --> O[cv2.imwrite(wfp_concat, frames_concatenated[0])];
    O --> P{Paste Back List Populated?};
    P -- Yes --> Q[cv2.imwrite(wfp, I_p_pstbk_lst[0])];
    P -- No --> R[cv2.imwrite(wfp, frames_concatenated[0])];

    H & N & Q & R --> S[Final Log Messages];
```
Sources:
* [src/live_portrait_pipeline.py:452-519]()
* `concat_frames()` [src/utils/video.py:84-102]()
* `images2video()` [src/utils/video.py:25-48]()
* `has_audio_stream()` [src/utils/video.py:151-187]()
* `add_audio_to_video()` [src/utils/video.py:190-208]()
* `cv2.imwrite()`

## 3. Integration with `LivePortraitWrapper` and `Cropper`

The `LivePortraitPipeline` relies heavily on two key components: `LivePortraitWrapper` and `Cropper`.

### 3.1. `LivePortraitWrapper`

The `LivePortraitWrapper` [src/live_portrait_wrapper.py:22-335]() encapsulates the core neural network models (appearance feature extractor, motion extractor, warping module, SPADE generator, and stitching/retargeting module). The pipeline interacts with the wrapper to:
*   Prepare source images/videos for model input (`prepare_source`, `prepare_videos`).
*   Extract 3D appearance features (`extract_feature_3d`).
*   Get implicit keypoint information (`get_kp_info`).
*   Transform keypoints based on pose, expression, and scale (`transform_keypoint`).
*   Perform eye and lip retargeting (`retarget_eye`, `retarget_lip`).
*   Apply stitching (`stitching`).
*   Execute the warping and decoding process (`warp_decode`).
*   Parse model outputs (`parse_output`).
*   Calculate eye and lip close ratios (`calc_ratio`, `calc_combined_eye_ratio`, `calc_combined_lip_ratio`).

Sources:
* [src/live_portrait_wrapper.py:22-335]()

### 3.2. `Cropper`

The `Cropper` [src/utils/cropper.py:41-311]() module handles face detection, landmark extraction, and image/video cropping. The pipeline uses the cropper to:
*   Crop source images (`crop_source_image`).
*   Crop source videos (`crop_source_video`).
*   Crop driving videos (`crop_driving_video`).
*   Calculate landmarks from already cropped images/videos (`calc_lmk_from_cropped_image`, `calc_lmks_from_cropped_video`).

Sources:
* [src/utils/cropper.py:41-311]()

## 4. Configuration Parameters

The behavior of the `LivePortraitPipeline` is extensively controlled by parameters defined in `ArgumentConfig` [src/config/argument_config.py:14-55]() and `InferenceConfig` [src/config/inference_config.py:38-62]().

| Parameter Name | Type | Description | Relevant Code |
| :------------- | :--- | :---------- | :------------ |
| `source` | `str` | Path to the source portrait (human) or video (human). | `args.source` [src/live_portrait_pipeline.py:87]() |
| `driving` | `str` | Path to driving video or motion template (.pkl). | `args.driving` [src/live_portrait_pipeline.py:102]() |
| `output_dir` | `str` | Directory to save output video. | `args.output_dir` [src/live_portrait_pipeline.py:452]() |
| `flag_use_half_precision` | `bool` | Whether to use half precision (FP16). | `inf_cfg.flag_use_half_precision` [src/live_portrait_pipeline.py:293]() |
| `flag_crop_driving_video` | `bool` | Whether to crop the driving video. | `inf_cfg.flag_crop_driving_video` [src/live_portrait_pipeline.py:153]() |
| `flag_normalize_lip` | `bool` | Whether to normalize the lip to a closed state before animation. | `inf_cfg.flag_normalize_lip` [src/live_portrait_pipeline.py:187]() |
| `flag_source_video_eye_retargeting` | `bool` | Whether to retarget eye-open scalar for source videos. | `inf_cfg.flag_source_video_eye_retargeting` [src/live_portrait_pipeline.py:188]() |
| `flag_eye_retargeting` | `bool` | Whether to transfer eye-open ratio from driving to source. | `inf_cfg.flag_eye_retargeting` [src/live_portrait_pipeline.py:398]() |
| `flag_lip_retargeting` | `bool` | Whether to transfer lip-open ratio from driving to source. | `inf_cfg.flag_lip_retargeting` [src/live_portrait_pipeline.py:421]() |
| `flag_stitching` | `bool` | Whether to stitch the animated face back to the original image. | `inf_cfg.flag_stitching` [src/live_portrait_pipeline.py:180]() |
| `flag_relative_motion` | `bool` | Whether to use relative motion. | `inf_cfg.flag_relative_motion` [src/live_portrait_pipeline.py:212]() |
| `flag_pasteback` | `bool` | Whether to paste-back the animated face. | `inf_cfg.flag_pasteback` [src/live_portrait_pipeline.py:180]() |
| `flag_do_crop` | `bool` | Whether to crop the source portrait or video. | `inf_cfg.flag_do_crop` [src/live_portrait_pipeline.py:180]() |
| `driving_option` | `Literal` | "expression-friendly" or "pose-friendly". | `inf_cfg.driving_option` [src/live_portrait_pipeline.py:389]() |
| `driving_multiplier` | `float` | Multiplier for driving motion. | `inf_cfg.driving_multiplier` [src/live_portrait_pipeline.py:439]() |
| `driving_smooth_observation_variance` | `float` | Smooth strength scalar for animated video. | `inf_cfg.driving_smooth_observation_variance` [src/live_portrait_pipeline.py:215]() |
| `audio_priority` | `Literal` | "source" or "driving" for audio merging. | `args.audio_priority` [src/live_portrait_pipeline.py:479]() |
| `animation_region` | `Literal` | "exp", "pose", "lip", "eyes", "all". | `inf_cfg.animation_region` [src/live_portrait_pipeline.py:219]() |
| `source_max_dim` | `int` | Max dimension for source image/video. | `inf_cfg.source_max_dim` [src/live_portrait_pipeline.py:89]() |
| `source_division` | `int` | Division factor for source image/video dimensions. | `inf_cfg.source_division` [src/live_portrait_pipeline.py:89]() |
| `det_thresh` | `float` | Detection threshold for face detection. | `crop_cfg.det_thresh` [src/utils/cropper.py:68]() |
| `scale` | `float` | Scale factor for cropping. | `crop_cfg.scale` [src/utils/cropper.py:135]() |
| `vx_ratio` | `float` | X-axis ratio for moving face in cropping space. | `crop_cfg.vx_ratio` [src/utils/cropper.py:136]() |
| `vy_ratio` | `float` | Y-axis ratio for moving face in cropping space. | `crop_cfg.vy_ratio` [src/utils/cropper.py:137]() |
| `flag_do_rot` | `bool` | Whether to conduct rotation during cropping. | `crop_cfg.flag_do_rot` [src/utils/cropper.py:138]() |
| `scale_crop_driving_video` | `float` | Scale factor for cropping driving video. | `crop_cfg.scale_crop_driving_video` [src/utils/cropper.py:252]() |
| `vx_ratio_crop_driving_video` | `float` | X-axis ratio for moving face in driving video cropping. | `crop_cfg.vx_ratio_crop_driving_video` [src/utils/cropper.py:253]() |
| `vy_ratio_crop_driving_video` | `float` | Y-axis ratio for moving face in driving video cropping. | `crop_cfg.vy_ratio_crop_driving_video` [src/utils/cropper.py:254]() |

Sources:
* [src/config/argument_config.py:14-55]()
* [src/config/inference_config.py:38-62]()
* [src/live_portrait_pipeline.py]()
* [src/utils/cropper.py]()

---

# Page: LivePortraitWrapper (Human)

# LivePortraitWrapper (Human)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)

</details>



## Purpose and Scope

This page documents the `LivePortraitWrapper` class, which is the core abstraction layer for managing and executing neural network inference in the LivePortrait human portrait animation system. The wrapper encapsulates five pre-trained neural network modules and provides methods for feature extraction, keypoint transformation, retargeting, stitching, and image generation.

This page focuses exclusively on the human portrait animation wrapper. For information about the animal variant, see [LivePortraitPipelineAnimal and Wrapper](#4.3). For details about how the wrapper is instantiated and used within the broader animation pipeline, see [LivePortraitPipeline (Human)](#4.1). For configuration parameters that control the wrapper's behavior, see [InferenceConfig](#5.2).

---

## Overview

`LivePortraitWrapper` is a Python class that serves as the interface between the animation pipeline and the underlying neural network models. It handles:

- **Model Loading**: Initializing five core neural network modules from checkpoint files
- **Device Management**: Placing models on the appropriate compute device (CUDA, MPS, or CPU)
- **Inference Execution**: Running forward passes through models with proper context management
- **Data Transformation**: Converting between NumPy arrays and PyTorch tensors, and normalizing/denormalizing image data
- **Feature Extraction**: Computing appearance features and motion keypoints from images
- **Keypoint Manipulation**: Transforming keypoints based on pose, expression, and scale
- **Retargeting**: Applying eye and lip retargeting adjustments
- **Image Generation**: Warping and decoding to produce animated frames

Sources: [src/live_portrait_wrapper.py:22-69]()

---

## Core Neural Network Modules

The wrapper manages five distinct neural network modules, each loaded from a separate checkpoint file:

| Module | Code Name | Checkpoint Config | Purpose |
|--------|-----------|-------------------|---------|
| Appearance Feature Extractor | `appearance_feature_extractor` | `checkpoint_F` | Extracts a 3D feature volume from the source image |
| Motion Extractor | `motion_extractor` | `checkpoint_M` | Extracts implicit keypoint information (pose, expression, scale, translation) from any image |
| Warping Module | `warping_module` | `checkpoint_W` | Warps the feature volume based on source and driving keypoints |
| SPADE Generator | `spade_generator` | `checkpoint_G` | Decodes the warped feature into a final image |
| Stitching & Retargeting Module | `stitching_retargeting_module` | `checkpoint_S` | Provides three sub-modules: stitching, eye retargeting, and lip retargeting |

All checkpoints are specified in [src/config/inference_config.py:21-26]().

Sources: [src/live_portrait_wrapper.py:44-61]()

---

## Initialization

### Constructor

The `__init__` method [src/live_portrait_wrapper.py:27-68]() performs the following steps:

1. **Store Configuration**: Saves the `InferenceConfig` object and extracts device settings
2. **Determine Compute Device**: Selects between CUDA, Apple Metal Performance Shaders (MPS), or CPU based on availability and configuration flags
3. **Load Model Configuration**: Reads the YAML file specified by `inference_cfg.models_config` to obtain architecture definitions
4. **Load All Five Modules**: Uses the `load_model` helper function to instantiate each module from its checkpoint
5. **Optional Compilation**: If `flag_do_torch_compile` is enabled, applies `torch.compile` to the warping module and SPADE generator for performance optimization
6. **Initialize Timer**: Creates a `Timer` object for performance profiling

### Device Selection Logic

The device selection follows this priority [src/live_portrait_wrapper.py:32-41]():

```
if flag_force_cpu is True:
    device = 'cpu'
else if torch.backends.mps.is_available():
    device = 'mps'  (Apple Silicon)
else:
    device = 'cuda:' + device_id
```

Sources: [src/live_portrait_wrapper.py:27-68](), [src/config/inference_config.py:38-51]()

---

## Data Preparation Methods

### prepare_source

Converts a single source image into a normalized PyTorch tensor suitable for model input.

**Input**: `img` — NumPy array of shape HxWx3, uint8, typically 256x256

**Output**: PyTorch tensor of shape 1x3xHxW, float32, normalized to [0, 1]

**Process** [src/live_portrait_wrapper.py:83-102]():
1. Resize to `input_shape` (default 256x256) if necessary
2. Add batch dimension if needed
3. Normalize to [0, 1] by dividing by 255
4. Clip to [0, 1] range
5. Permute from HxWx3 to 3xHxW format
6. Move to the configured device

Sources: [src/live_portrait_wrapper.py:83-102]()

### prepare_videos

Converts a sequence of video frames into a normalized PyTorch tensor.

**Input**: `imgs` — List or NumPy array of frames, each HxWx3, uint8

**Output**: PyTorch tensor of shape Tx1x3xHxW, float32, normalized to [0, 1]

**Process** [src/live_portrait_wrapper.py:104-120]():
1. Convert list to NumPy array if necessary
2. Normalize to [0, 1]
3. Clip to [0, 1]
4. Permute from TxHxWx3 to Tx1x3xHxW
5. Move to device

Sources: [src/live_portrait_wrapper.py:104-120]()

---

## Feature Extraction Methods

### extract_feature_3d

Extracts the 3D appearance feature volume from a prepared image tensor using the appearance feature extractor module.

**Input**: `x` — PyTorch tensor of shape Bx3xHxW, normalized to [0, 1]

**Output**: Feature tensor of shape Bx32x16x64x64 (feature volume)

**Execution Context**: Runs with `torch.no_grad()` and optional half-precision inference [src/live_portrait_wrapper.py:122-129]()

Sources: [src/live_portrait_wrapper.py:122-129]()

### get_kp_info

Extracts implicit keypoint information from a prepared image tensor using the motion extractor module.

**Input**: `x` — PyTorch tensor of shape Bx3xHxW, normalized to [0, 1]

**Output**: Dictionary containing:
- `pitch`, `yaw`, `roll` — Head pose angles (Bx1 each, in degrees)
- `kp` — Keypoint positions (BxNx3, where N is typically 20)
- `exp` — Expression deformation (BxNx3)
- `t` — Translation vector (Bx3)
- `scale` — Scale factor (Bx1)

**Optional Refinement** [src/live_portrait_wrapper.py:131-155]():
If `flag_refine_info=True` (default), the method converts raw pose predictions to degrees and reshapes tensors to the standard format shown above.

Sources: [src/live_portrait_wrapper.py:131-155]()

### get_fs_and_kp_info

A convenience method that extracts both appearance features and keypoint information for the source image and the first frame of the driving video in a single call.

**Inputs**:
- `source_prepared` — Prepared source image tensor
- `driving_first_frame` — Prepared first frame of driving video

**Outputs**: Tuple of five elements:
1. `source_kp_info` — Keypoint dict for source
2. `source_rotation` — 3x3 rotation matrix for source pose
3. `source_feature_3d` — Feature volume for source
4. `driving_first_frame_kp_info` — Keypoint dict for driving first frame
5. `driving_first_frame_rotation` — 3x3 rotation matrix for driving first frame

Sources: [src/live_portrait_wrapper.py:165-182]()

---

## Keypoint Transformation

### transform_keypoint

Applies pose, expression, and scale transformations to keypoints according to the formula: `s * (R * x_c,s + exp) + t`

**Input**: `kp_info` — Dictionary with keys `kp`, `pitch`, `yaw`, `roll`, `t`, `exp`, `scale`

**Output**: Transformed keypoints of shape BxNx3

**Process** [src/live_portrait_wrapper.py:184-212]():
1. Extract pose angles and convert to degrees
2. Compute 3x3 rotation matrix from pitch, yaw, roll
3. Apply rotation to canonical keypoints
4. Add expression deformation
5. Scale by scale factor
6. Add translation (only x, y components)

Sources: [src/live_portrait_wrapper.py:184-212]()

---

## Retargeting Methods

Retargeting allows fine-grained control over specific facial features (eyes and lips) by applying learned deltas to keypoints.

### retarget_eye

Applies eye retargeting based on eye closure ratio.

**Inputs**:
- `kp_source` — Source keypoints of shape BxNx3
- `eye_close_ratio` — Eye closure ratio of shape Bx3

**Output**: Delta adjustment of shape BxNx3

**Process** [src/live_portrait_wrapper.py:214-225]():
1. Concatenate keypoints and eye closure ratio
2. Pass through the eye retargeting sub-module
3. Reshape output to BxNx3

Sources: [src/live_portrait_wrapper.py:214-225]()

### retarget_lip

Applies lip retargeting based on lip closure ratio.

**Inputs**:
- `kp_source` — Source keypoints of shape BxNx3
- `lip_close_ratio` — Lip closure ratio of shape Bx2

**Output**: Delta adjustment of shape BxNx3

**Process** [src/live_portrait_wrapper.py:227-238]():
1. Concatenate keypoints and lip closure ratio
2. Pass through the lip retargeting sub-module
3. Reshape output to BxNx3

Sources: [src/live_portrait_wrapper.py:227-238]()

### stitch

Internal method that computes stitching deltas by concatenating source and driving keypoints and passing them through the stitching sub-module.

**Inputs**:
- `kp_source` — Source keypoints of shape BxNx3
- `kp_driving` — Driving keypoints of shape BxNx3

**Output**: Stitching delta of shape Bx(3*N+2)

Sources: [src/live_portrait_wrapper.py:240-251]()

### stitching

Public method that applies stitching adjustments to driving keypoints to align them with the source face structure.

**Inputs**:
- `kp_source` — Source keypoints of shape BxNx3
- `kp_driving` — Driving keypoints of shape BxNx3

**Output**: Adjusted driving keypoints of shape BxNx3

**Process** [src/live_portrait_wrapper.py:253-274]():
1. If stitching module is available, compute stitching delta
2. Extract expression delta (first 3*N components) and translation delta (last 2 components)
3. Add deltas to driving keypoints
4. Return adjusted keypoints (or original if module unavailable)

Sources: [src/live_portrait_wrapper.py:253-274]()

---

## Image Generation

### warp_decode

Combines the appearance feature volume with source and driving keypoints to generate the final animated frame.

**Inputs**:
- `feature_3d` — Feature volume of shape Bx32x16x64x64
- `kp_source` — Source keypoints of shape BxNx3
- `kp_driving` — Driving keypoints of shape BxNx3

**Output**: Dictionary containing:
- `out` — Generated image tensor of shape Bx3xHxW
- Additional intermediate tensors from the warping module

**Process** [src/live_portrait_wrapper.py:276-298]():
1. Pass feature volume and keypoints through the warping module to obtain warped features
2. Pass warped features through the SPADE generator to decode into an image
3. If half-precision is enabled, convert output tensors to float32
4. Return dictionary with all outputs

**Optimization**: If `torch.compile` is enabled, marks the beginning of a new CUDA graph step for better performance.

Sources: [src/live_portrait_wrapper.py:276-298]()

### parse_output

Converts the generated image tensor back to a NumPy array in standard image format.

**Input**: `out` — PyTorch tensor of shape 1x3xHxW, float32, normalized to [0, 1]

**Output**: NumPy array of shape 1xHxWx3, uint8, in range [0, 255]

**Process** [src/live_portrait_wrapper.py:300-308]():
1. Permute from 3xHxW to HxWx3
2. Move to CPU and convert to NumPy
3. Clip to [0, 1]
4. Scale to [0, 255] and convert to uint8

Sources: [src/live_portrait_wrapper.py:300-308]()

---

## Ratio Calculation Methods

These methods compute facial feature closure ratios used for retargeting.

### calc_ratio

Computes eye and lip closure ratios for a list of landmark sets.

**Input**: `lmk_lst` — List of landmark arrays

**Output**: Tuple of two lists:
- `input_eye_ratio_lst` — Eye closure ratios
- `input_lip_ratio_lst` — Lip closure ratios

Sources: [src/live_portrait_wrapper.py:310-318]()

### calc_combined_eye_ratio

Combines source eye closure ratio with driving eye closure ratio.

**Inputs**:
- `c_d_eyes_i` — Driving eye closure ratio
- `source_lmk` — Source landmarks

**Output**: Combined ratio tensor of shape 1x2

Sources: [src/live_portrait_wrapper.py:320-326]()

### calc_combined_lip_ratio

Combines source lip closure ratio with driving lip closure ratio.

**Inputs**:
- `c_d_lip_i` — Driving lip closure ratio
- `source_lmk` — Source landmarks

**Output**: Combined ratio tensor of shape 1x2

Sources: [src/live_portrait_wrapper.py:328-334]()

---

## Inference Context Management

### inference_ctx

Returns a context manager for inference execution that handles device-specific precision settings.

**Behavior** [src/live_portrait_wrapper.py:70-76]():
- On MPS (Apple Silicon): Returns `nullcontext()` (no special handling)
- On CUDA/CPU: Returns `torch.autocast` context with float16 precision if `flag_use_half_precision` is enabled

This context is used to wrap all model forward passes to enable optional half-precision inference for performance improvement.

Sources: [src/live_portrait_wrapper.py:70-76]()

---

## Configuration Updates

### update_config

Allows runtime modification of inference configuration parameters.

**Input**: `user_args` — Dictionary of parameter names and values

**Process** [src/live_portrait_wrapper.py:78-81]():
1. Iterate through user_args
2. For each key that exists in `self.inference_cfg`, update its value

This method enables dynamic adjustment of animation parameters without reinitializing the wrapper.

Sources: [src/live_portrait_wrapper.py:78-81]()

---

## Data Flow Diagram

The following diagram illustrates how data flows through the wrapper's methods during a typical animation frame generation:

```mermaid
graph LR
    A["source_image<br/>HxWx3 uint8"] --> B["prepare_source"]
    C["driving_frame<br/>HxWx3 uint8"] --> D["prepare_videos"]
    
    B --> E["source_prepared<br/>1x3xHxW float32"]
    D --> F["driving_prepared<br/>1x3xHxW float32"]
    
    E --> G["extract_feature_3d"]
    E --> H["get_kp_info"]
    F --> I["get_kp_info"]
    
    G --> J["feature_3d<br/>1x32x16x64x64"]
    H --> K["source_kp_info<br/>dict"]
    I --> L["driving_kp_info<br/>dict"]
    
    K --> M["transform_keypoint"]
    L --> M
    
    M --> N["kp_driving_transformed<br/>1xNx3"]
    
    K --> O["stitching"]
    N --> O
    
    O --> P["kp_driving_stitched<br/>1xNx3"]
    
    J --> Q["warp_decode"]
    K --> Q
    P --> Q
    
    Q --> R["ret_dct<br/>dict with out"]
    
    R --> S["parse_output"]
    
    S --> T["output_image<br/>1xHxWx3 uint8"]
```

Sources: [src/live_portrait_wrapper.py:83-308]()

---

## Module Interaction Diagram

The following diagram shows how the five neural network modules interact within the wrapper:

```mermaid
graph TD
    A["source_image<br/>1x3xHxW"] --> B["appearance_feature_extractor<br/>F"]
    A --> C["motion_extractor<br/>M"]
    
    D["driving_image<br/>1x3xHxW"] --> C
    
    B --> E["feature_3d<br/>1x32x16x64x64"]
    C --> F["kp_info<br/>pose, exp, scale, t"]
    
    F --> G["transform_keypoint"]
    G --> H["kp_transformed<br/>1xNx3"]
    
    H --> I["stitching_retargeting_module<br/>stitching sub-module"]
    H --> I
    
    I --> J["kp_stitched<br/>1xNx3"]
    
    E --> K["warping_module<br/>W"]
    H --> K
    J --> K
    
    K --> L["warped_feature<br/>1x256x64x64"]
    
    L --> M["spade_generator<br/>G"]
    
    M --> N["output_image<br/>1x3xHxW"]
```

Sources: [src/live_portrait_wrapper.py:44-61]()

---

## Performance Optimization

The wrapper supports two key optimization strategies:

### Half-Precision Inference

When `flag_use_half_precision` is enabled (default: True), the wrapper uses `torch.autocast` to execute models in float16 precision, reducing memory usage and improving speed while maintaining acceptable quality.

### torch.compile

When `flag_do_torch_compile` is enabled, the warping module and SPADE generator are compiled using `torch.compile(..., mode='max-autotune')` for further performance gains. Error suppression is enabled to gracefully fall back to eager execution if compilation fails.

Sources: [src/live_portrait_wrapper.py:63-66](), [src/config/inference_config.py:38, 51]()

---

## Relationship to Other Components

The `LivePortraitWrapper` is instantiated by [LivePortraitPipeline](#4.1) and receives its configuration from [InferenceConfig](#5.2). The wrapper's methods are called in sequence by the pipeline's `execute` method to animate frames. The wrapper does not directly interact with the `Cropper` module; instead, the pipeline handles cropping and passes prepared images to the wrapper.

Sources: [src/live_portrait_wrapper.py:1-385]()

---

# Page: LivePortraitPipelineAnimal and Wrapper

# LivePortraitPipelineAnimal and Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app_animals.py](app_animals.py)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [assets/examples/source/s33.jpg](assets/examples/source/s33.jpg)
- [inference_animals.py](inference_animals.py)
- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_pipeline_animal.py](src/live_portrait_pipeline_animal.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)

</details>



This document details the specialized components for animating animal portraits within the LivePortrait system: `LivePortraitPipelineAnimal` and `LivePortraitWrapperAnimal`. It covers their architecture, key functionalities, and how they differ from their human-centric counterparts. For information on the general human animation pipeline, see [4.1 LivePortraitPipeline (Human)]() and [4.2 LivePortraitWrapper (Human)]().

## LivePortraitPipelineAnimal Overview

The `LivePortraitPipelineAnimal` class orchestrates the animal portrait animation process. It manages the flow from input loading and preprocessing to core model inference and final output generation. This pipeline is specifically adapted for animal subjects, primarily by integrating with `LivePortraitWrapperAnimal` for model handling and `Cropper` for animal face detection.

### Core Responsibilities

*   **Input Handling**: Loads source images and driving videos/motion templates.
*   **Preprocessing**: Utilizes the `Cropper` to detect and crop animal faces from source images and driving videos.
*   **Motion Template Generation**: Can generate motion templates from driving videos to accelerate subsequent inferences and protect privacy.
*   **Animation Execution**: Iterates through driving frames, applies motion to the source, and generates animated output frames using `LivePortraitWrapperAnimal`.
*   **Postprocessing**: Handles paste-back operations, video concatenation, and audio merging to produce final animated video and GIF outputs.

### Pipeline Flow

The following diagram illustrates the high-level execution flow within `LivePortraitPipelineAnimal`:

```mermaid
graph TD
    subgraph "Input Stage"
        A[".py User Input<br/>(Source Image, Driving Video/Template)"]
    end

    subgraph "Initialization"
        B["LivePortraitPipelineAnimal.__init__()"]
        C["LivePortraitWrapperAnimal.__init__()"]
        D["Cropper.__init__()<br/>(image_type='animal_face')"]
    end

    subgraph "Execution (execute() method)"
        E["Load Source Image<br/>(resize_to_limit)"]
        F["Process Driving Info<br/>(Video or Template)"]
        G{{"Is Driving a Template?"}}
        H["Load Driving Template"]
        I["Load Driving Video<br/>(load_video)"]
        J["Crop Driving Video<br/>(Cropper.crop_driving_video)"]
        K["Make Motion Template<br/>(make_motion_template)"]
        L["Dump Motion Template<br/>(.pkl)"]
        M["Crop Source Image<br/>(Cropper.crop_source_image)"]
        N["Prepare Source for Wrapper<br/>(LivePortraitWrapperAnimal.prepare_source)"]
        O["Extract Source Keypoints & Features<br/>(get_kp_info, extract_feature_3d)"]
        P["Loop through Driving Frames"]
        Q["Apply Motion & Generate Frame<br/>(warp_decode)"]
        R["Parse Output Frame"]
        S["Optional: Paste Back<br/>(paste_back)"]
        T["Collect Animated Frames"]
        U["Concatenate Frames<br/>(concat_frames)"]
        V["Generate Output Videos/GIFs<br/>(images2video, add_audio_to_video, video2gif)"]
    end

    A --> B
    B --> C
    B --> D
    A --> E
    E --> M
    M --> N
    N --> O
    A --> F
    F --> G
    G -- "Yes" --> H
    G -- "No" --> I
    I --> J
    J --> K
    K --> L
    H --> P
    L --> P
    O --> P
    P --> Q
    Q --> R
    R --> S
    S --> T
    T --> U
    U --> V
```
Sources:
*   `src/live_portrait_pipeline_animal.py`
*   `src/live_portrait_wrapper.py`
*   `src/config/inference_config.py`

## LivePortraitWrapperAnimal

The `LivePortraitWrapperAnimal` class is a specialized version of `LivePortraitWrapper` [src/live_portrait_wrapper.py]() designed to load and manage neural network models specifically trained for animal subjects. It inherits most of its core functionalities from `LivePortraitWrapper` but overrides the model loading mechanism to point to animal-specific checkpoints.

### Key Differences from Human Wrapper

The primary distinction lies in the `__init__` method [src/live_portrait_wrapper.py:341-385](), where it loads animal-specific model weights.

*   **Model Checkpoints**: Instead of loading human model checkpoints (e.g., `checkpoint_F`), it loads animal-specific checkpoints (e.g., `checkpoint_F_animal`) as defined in `InferenceConfig` [src/config/inference_config.py:29-35]().
*   **Feature Limitations**: As noted in the changelog [assets/docs/changelog/2024-08-02.md:21](), the animal model currently does not support stitching and retargeting modules. While `stitching_retargeting_module` is still initialized, it is explicitly recommended to disable stitching (`--no_flag_stitching`) when running the animal mode. This implies that functionalities like `retarget_eye()`, `retarget_lip()`, and `stitching()` within the wrapper, while present, may not be fully utilized or effective for animal subjects.

### Model Loading in LivePortraitWrapperAnimal

The `LivePortraitWrapperAnimal` loads the following animal-specific models:

| Model Component                  | Purpose                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   
```

Sources:
*   `src/live_portrait_pipeline_animal.py`
*   `src/live_portrait_wrapper.py`
*   `src/config/inference_config.py`

### `LivePortraitPipelineAnimal` Class

The `LivePortraitPipelineAnimal` class [src/live_portrait_pipeline_animal.py:38-237]() is responsible for the overall execution flow for animal portrait animation.

#### `__init__(self, inference_cfg: InferenceConfig, crop_cfg: CropConfig)`

Initializes the animal animation pipeline.

*   **`inference_cfg`**: An instance of `InferenceConfig` containing model and runtime parameters.
*   **`crop_cfg`**: An instance of `CropConfig` containing cropping parameters.

This method initializes two core components:
1.  `self.live_portrait_wrapper_animal`: An instance of `LivePortraitWrapperAnimal` [src/live_portrait_pipeline_animal.py:41](), responsible for loading and managing the animal-specific neural network models.
2.  `self.cropper`: An instance of `Cropper` [src/live_portrait_pipeline_animal.py:42](), configured for animal face detection (`image_type='animal_face'`).

#### `make_motion_template(self, I_lst, **kwargs)`

Generates a motion template from a list of driving frames.

*   **`I_lst`**: A batch of driving frames (e.g., `Tx1x3xHxW` tensor).
*   **`kwargs`**: Additional keyword arguments, including `output_fps`.

This method processes each frame in `I_lst` to extract keypoint information (scale, rotation, expression, translation) using `self.live_portrait_wrapper_animal.get_kp_info()` [src/live_portrait_pipeline_animal.py:55](). It then stores this information in a dictionary format, which can be saved as a `.pkl` file for later use, avoiding redundant processing of driving videos.

#### `execute(self, args: ArgumentConfig)`

Executes the animal portrait animation process end-to-end.

*   **`args`**: An instance of `ArgumentConfig` containing all user-specified arguments.

This method performs the following steps:
1.  **Load Source Image**: Loads the source image specified by `args.source` and resizes it [src/live_portrait_pipeline_animal.py:77-78]().
2.  **Process Driving Information**:
    *   Checks if `args.driving` is a pre-existing motion template (`.pkl` file) [src/live_portrait_pipeline_animal.py:84](). If so, it loads the template directly.
    *   If `args.driving` is a video, it loads the video frames [src/live_portrait_pipeline_animal.py:106](), optionally crops them using `self.cropper.crop_driving_video()` [src/live_portrait_pipeline_animal.py:112](), and then generates a motion template using `make_motion_template()` [src/live_portrait_pipeline_animal.py:124](). This generated template is then saved [src/live_portrait_pipeline_animal.py:127]().
3.  **Prepare for Paste-back**: If `flag_pasteback` is enabled, it prepares the mask for pasting the animated face back onto the original background [src/live_portrait_pipeline_animal.py:134-136]().
4.  **Process Source Information**:
    *   Crops the source image using `self.cropper.crop_source_image()` [src/live_portrait_pipeline_animal.py:141]().
    *   Prepares the cropped source image for the neural network using `self.live_portrait_wrapper_animal.prepare_source()` [src/live_portrait_pipeline_animal.py:147]().
    *   Extracts keypoint information and 3D features from the source using `self.live_portrait_wrapper_animal.get_kp_info()` and `self.live_portrait_wrapper_animal.extract_feature_3d()` [src/live_portrait_pipeline_animal.py:148-151]().
5.  **Animate Frames**: Iterates through each frame of the driving motion template [src/live_portrait_pipeline_animal.py:159-187]():
    *   Retrieves driving keypoint information.
    *   Calculates the transformed driving keypoints, applying motion multiplier [src/live_portrait_pipeline_animal.py:176]().
    *   Optionally applies stitching (though not recommended for animals) [src/live_portrait_pipeline_animal.py:179-182]().
    *   Generates the animated frame using `self.live_portrait_wrapper_animal.warp_decode()` [src/live_portrait_pipeline_animal.py:185]().
    *   Parses the output and optionally pastes it back onto the original background.
6.  **Generate Outputs**:
    *   Concatenates driving frames, source image, and animated frames into a single video [src/live_portrait_pipeline_animal.py:199]().
    *   Generates the final animated video (with optional audio from the driving video) [src/live_portrait_pipeline_animal.py:212-225]().
    *   Generates a GIF version of the animated video [src/live_portrait_pipeline_animal.py:233]().

Sources:
*   `src/live_portrait_pipeline_animal.py`
*   `src/config/inference_config.py`
*   `src/config/crop_config.py`
*   `src/config/argument_config.py`
*   `src/live_portrait_wrapper.py`

## `LivePortraitWrapperAnimal` Class

The `LivePortraitWrapperAnimal` class [src/live_portrait_wrapper.py:337-385]() is a subclass of `LivePortraitWrapper` [src/live_portrait_wrapper.py:21-335]() and serves as the interface to the animal-specific deep learning models.

### `__init__(self, inference_cfg: InferenceConfig)`

Initializes the `LivePortraitWrapperAnimal` instance.

*   **`inference_cfg`**: An instance of `InferenceConfig` containing model paths and runtime settings.

This constructor performs the following actions:
1.  **Device Configuration**: Determines the appropriate device (`cuda`, `mps`, or `cpu`) based on `inference_cfg.device_id` and `inference_cfg.flag_force_cpu` [src/live_portrait_wrapper.py:346-356]().
2.  **Model Configuration Loading**: Loads the model architecture configuration from `inference_cfg.models_config` [src/live_portrait_wrapper.py:358]().
3.  **Animal Model Loading**: Loads the animal-specific model checkpoints for the appearance feature extractor (`F`), motion extractor (`M`), warping module (`W`), and SPADE generator (`G`) [src/live_portrait_wrapper.py:360-371](). These paths are specified in `inference_cfg` using `_animal` suffixes (e.g., `checkpoint_F_animal`).
4.  **Stitching and Retargeting Module Loading**: Loads the `stitching_retargeting_module` using `inference_cfg.checkpoint_S_animal` [src/live_portrait_wrapper.py:373-376](). It's important to note that for animal models, this module is currently based on the human model and its functionality (stitching, eye/lip retargeting) is not fully trained or recommended for animal subjects [assets/docs/changelog/2024-08-02.md:21]().
5.  **Optimization**: If `inference_cfg.flag_do_torch_compile` is enabled, it compiles the `warping_module` and `spade_generator` using `torch.compile` for potential performance improvements [src/live_portrait_wrapper.py:379-382]().

### Inherited Functionalities

`LivePortraitWrapperAnimal` inherits all other methods from `LivePortraitWrapper`, including:

*   `inference_ctx()`: Manages the inference context (e.g., `torch.autocast` for half-precision).
*   `update_config()`: Updates internal configuration parameters.
*   `prepare_source()`: Preprocesses a single source image.
*   `prepare_videos()`: Preprocesses a list of video frames.
*   `extract_feature_3d()`: Extracts 3D appearance features using the `appearance_feature_extractor`.
*   `get_kp_info()`: Extracts implicit keypoint information using the `motion_extractor`.
*   `get_pose_dct()`: Extracts pose information (pitch, yaw, roll).
*   `get_fs_and_kp_info()`: Combines feature and keypoint extraction for source and driving first frame.
*   `transform_keypoint()`: Transforms implicit keypoints based on pose, shift, and expression.
*   `retarget_eye()`: (Functionally limited for animals) Retargets eye movements.
*   `retarget_lip()`: (Functionally limited for animals) Retargets lip movements.
*   `stitch()`: (Functionally limited for animals) Performs stitching.
*   `stitching()`: (Functionally limited for animals) Orchestrates the stitching process.
*   `warp_decode()`: Performs warping and decoding to generate an output image.
*   `parse_output()`: Converts the model output tensor to a displayable image format.
*   `calc_ratio()`: Calculates eye and lip close ratios.
*   `calc_combined_eye_ratio()`: Calculates combined eye ratios.
*   `calc_combined_lip_ratio()`: Calculates combined lip ratios.

Sources:
*   `src/live_portrait_wrapper.py`
*   `src/config/inference_config.py`
*   `assets/docs/changelog/2024-08-02.md`

## Configuration for Animal Mode

The `InferenceConfig` dataclass [src/config/inference_config.py]() plays a crucial role in configuring the `LivePortraitWrapperAnimal`. It defines the paths to the animal-specific model checkpoints.

```python
@dataclass(repr=False)
class InferenceConfig(PrintableConfig):
    # ... human model config ...

    # ANIMAL MODEL CONFIG, NOT EXPORTED PARAMS
    version_animals = "_v1.1" # new (v1.1) version
    checkpoint_F_animal: str = make_abs_path(f'../../pretrained_weights/liveportrait_animals/base_models{version_animals}/appearance_feature_extractor.pth')
    checkpoint_M_animal: str = make_abs_path(f'../../pretrained_weights/liveportrait_animals/base_models{version_animals}/motion_extractor.pth')
    checkpoint_G_animal: str = make_abs_path(f'../../pretrained_weights/liveportrait_animals/base_models{version_animals}/spade_generator.pth')
    checkpoint_W_animal: str = make_abs_path(f'../../pretrained_weights/liveportrait_animals/base_models{version_animals}/warping_module.pth')
    checkpoint_S_animal: str = make_abs_path('../../pretrained_weights/liveportrait/retargeting_models/stitching_retargeting_module.pth') # NOTE: use human temporarily!

    # ... other exported/not exported params ...
```

As shown above, the `_animal` suffixed fields in `InferenceConfig` point to the pretrained weights located in the `pretrained_weights/liveportrait_animals` directory. Notably, `checkpoint_S_animal` currently points to the human `stitching_retargeting_module.pth`, indicating the current limitation in animal-specific retargeting and stitching.

Sources:
*   `src/config/inference_config.py`

---

# Page: Configuration System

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

# Page: ArgumentConfig

# ArgumentConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [app.py](app.py)
- [inference.py](inference.py)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/check_windows_port.py](src/utils/check_windows_port.py)
- [src/utils/video.py](src/utils/video.py)

</details>



This document details the `ArgumentConfig` dataclass, which serves as the central repository for all command-line interface (CLI) and Gradio user interface (UI) parameters within the LivePortrait project. It explains its structure, purpose, and how it is parsed and utilized to configure the system's behavior. For information on how these global arguments are refined into specific configurations for inference and cropping, see [InferenceConfig](#5.2) and [CropConfig](#5.3).

## Purpose and Role

The `ArgumentConfig` class [src/config/argument_config.py:12-57]() is designed to consolidate all user-configurable parameters into a single, unified structure. This approach simplifies argument parsing for both CLI and Gradio interfaces, ensuring consistency across different interaction methods. When the application starts, `tyro.cli(ArgumentConfig)` [inference.py:39]() or Gradio UI parsing [app.py:33]() populates an instance of `ArgumentConfig` with values provided by the user or default values. This instance then acts as the primary source of truth for all subsequent configuration steps.

## Structure of ArgumentConfig

The `ArgumentConfig` dataclass is organized into several logical sections, each grouping related parameters.

### Input Arguments

These parameters define the source and driving content, and the output location.

| Parameter Name | Type | Default Value | Description |
| :------------- | :--- | :------------ | :---------- |
| `source` | `str` | `../../assets/examples/source/s0.jpg` | Path to the source portrait (human/animal) or video (human). |
| `driving` | `str` | `../../assets/examples/driving/d0.mp4` | Path to the driving video or motion template (`.pkl` format). |
| `output_dir` | `str` | `animations/` | Directory to save the output video. |

Sources: [src/config/argument_config.py:16-18]()

### Inference Arguments

These parameters control various aspects of the animation inference process, including performance, retargeting, and motion control.

| Parameter Name | Type | Default Value | Description |
| :------------- | :--- | :------------ | :---------- |
| `flag_use_half_precision` | `bool` | `True` | Whether to use half-precision (FP16) for inference. Set to `False` if black boxes appear due to GPU incompatibility. |
| `flag_crop_driving_video` | `bool` | `False` | Whether to crop the driving video if the driving input is a video. |
| `device_id` | `int` | `0` | GPU device ID to use. |
| `flag_force_cpu` | `bool` | `False` | Force CPU inference (Work In Progress). |
| `flag_normalize_lip` | `bool` | `False` | Whether to normalize the lip to a closed state before animation. Only effective when `flag_eye_retargeting` and `flag_lip_retargeting` are `False`. |
| `flag_source_video_eye_retargeting` | `bool` | `False` | When the input is a source video, whether to make the eye-open scalar of each frame the same as the first source frame before animation. Only effective when `flag_eye_retargeting` and `flag_lip_retargeting` are `False`. May cause inter-frame jittering. |
| `flag_eye_retargeting` | `bool` | `False` | Whether to transfer the eyes-open ratio of each driving frame to the source image or corresponding source frame. Not recommended to be `True` (Work In Progress). |
| `flag_lip_retargeting` | `bool` | `False` | Whether to transfer the lip-open ratio of each driving frame to the source image or corresponding source frame. Not recommended to be `True` (Work In Progress). |
| `flag_stitching` | `bool` | `True` | Recommended `True` if head movement is small, `False` if head movement is large or the source image is an animal. |
| `flag_relative_motion` | `bool` | `True` | Whether to use relative motion. |
| `flag_pasteback` | `bool` | `True` | Whether to paste-back/stitch the animated face cropping from the face-cropping space to the original image space. |
| `flag_do_crop` | `bool` | `True` | Whether to crop the source portrait or video to the face-cropping space. |
| `driving_option` | `Literal["expression-friendly", "pose-friendly"]` | `"expression-friendly"` | "expression-friendly" adapts driving motion with a global multiplier, suitable for human images. |
| `driving_multiplier` | `float` | `1.0` | Used only when `driving_option` is "expression-friendly". |
| `driving_smooth_observation_variance` | `float` | `3e-7` | Smooth strength scalar for the animated video when the input is a source video. Larger values result in smoother videos but may reduce motion accuracy. |
| `audio_priority` | `Literal['source', 'driving']` | `'driving'` | Whether to use audio from the source or driving video. |
| `animation_region` | `Literal["exp", "pose", "lip", "eyes", "all"]` | `"all"` | The region where animation is performed: "exp" (expression), "pose" (head pose), "lip", "eyes", or "all". |

Sources: [src/config/argument_config.py:21-37]()

### Source Crop Arguments

These parameters control the cropping behavior for the source image or video.

| Parameter Name | Type | Default Value | Description |
| :------------- | :--- | :------------ | :---------- |
| `det_thresh` | `float` | `0.15` | Detection threshold for face detection. |
| `scale` | `float` | `2.3` | The ratio of face area is smaller if scale is larger. |
| `vx_ratio` | `float` | `0` | The ratio to move the face to the left or right in cropping space. |
| `vy_ratio` | `float` | `-0.125` | The ratio to move the face up or down in cropping space. |
| `flag_do_rot` | `bool` | `True` | Whether to conduct rotation when `flag_do_crop` is `True`. |
| `source_max_dim` | `int` | `1280` | The maximum dimension (height or width) of the source image or video. Can be changed to a larger number, e.g., 1920. |
| `source_division` | `int` | `2` | Ensures the height and width of the source image or video are divisible by this number. |

Sources: [src/config/argument_config.py:39-46]()

### Driving Crop Arguments

These parameters specifically control the cropping behavior for the driving video.

| Parameter Name | Type | Default Value | Description |
| :------------- | :--- | :------------ | :---------- |
| `scale_crop_driving_video` | `float` | `2.2` | Scale factor for cropping the driving video. |
| `vx_ratio_crop_driving_video` | `float` | `0.` | Adjusts the x-offset for driving video cropping. |
| `vy_ratio_crop_driving_video` | `float` | `-0.1` | Adjusts the y-offset for driving video cropping. |

Sources: [src/config/argument_config.py:48-51]()

### Gradio Arguments

These parameters are specific to the Gradio web interface.

| Parameter Name | Type | Default Value | Description |
| :------------- | :--- | :------------ | :---------- |
| `server_port` | `int` | `8890` | Port for the Gradio server. |
| `share` | `bool` | `False` | Whether to share the server publicly. |
| `server_name` | `Optional[str]` | `"127.0.0.1"` | Sets the local server name; "0.0.0.0" broadcasts to all. |
| `flag_do_torch_compile` | `bool` | `False` | Whether to use `torch.compile` for acceleration. |
| `gradio_temp_dir` | `Optional[str]` | `None` | Directory to save Gradio temporary files. |

Sources: [src/config/argument_config.py:53-57]()

## Configuration Flow

The `ArgumentConfig` plays a pivotal role in the system's configuration flow, acting as the initial aggregation point for all user-defined settings.

### Diagram: ArgumentConfig in the Configuration Flow

```mermaid
graph TD
    User_Input[User Input<br/>(CLI args or Gradio UI)] --> Tyro_Parse[tyro.cli(ArgumentConfig)<br/>or Gradio UI parsing]
    Tyro_Parse --> ArgConfig_Instance["ArgumentConfig<br/>(Full set of parameters)"]

    ArgConfig_Instance --> PartialFields_Inf["partial_fields(InferenceConfig, ArgConfig_Instance.__dict__)"]
    ArgConfig_Instance --> PartialFields_Crop["partial_fields(CropConfig, ArgConfig_Instance.__dict__)"]

    PartialFields_Inf --> InfConfig_Instance["InferenceConfig<br/>(Model & Runtime parameters)"]
    PartialFields_Crop --> CropConfig_Instance["CropConfig<br/>(Cropping parameters)"]

    InfConfig_Instance --> LP_Wrapper_Init["LivePortraitWrapper.__init__<br/>or LivePortraitWrapperAnimal.__init__"]
    CropConfig_Instance --> Cropper_Init["Cropper.__init__"]

    LP_Wrapper_Init --> LP_Wrapper_Obj[LivePortraitWrapper<br/>(Loaded Models)]
    Cropper_Init --> Cropper_Obj[Cropper<br/>(Initialized Detectors)]

    LP_Wrapper_Obj --> LP_Pipeline_Init["LivePortraitPipeline.__init__<br/>or LivePortraitPipelineAnimal.__init__"]
    Cropper_Obj --> LP_Pipeline_Init

    LP_Pipeline_Init --> LP_Pipeline_Obj[LivePortraitPipeline<br/>or LivePortraitPipelineAnimal]

    LP_Pipeline_Obj --> LP_Pipeline_Execute["LP_Pipeline.execute(ArgConfig_Instance)"]

    style ArgConfig_Instance fill:#f0f4c3
    style InfConfig_Instance fill:#f0f4c3
    style CropConfig_Instance fill:#f0f4c3
    style LP_Wrapper_Obj fill:#fff3cd
    style Cropper_Obj fill:#e1f5ff
    style LP_Pipeline_Obj fill:#c8e6c9
```

The diagram illustrates that user input, whether from the command line or the Gradio UI, is first processed to create an instance of `ArgumentConfig`. This single `ArgumentConfig` instance then serves as the source for populating `InferenceConfig` and `CropConfig` objects using the `partial_fields` utility function [inference.py:17-18](). These specialized configuration objects are then passed to their respective components (`LivePortraitWrapper` and `Cropper`) during initialization. Finally, the `LivePortraitPipeline` is instantiated with these components and the original `ArgumentConfig` instance is passed to its `execute` method [inference.py:62](), ensuring all parameters are available throughout the animation process.

Sources: [inference.py:39-62](), [app.py:33-51]()

## Usage in CLI and Gradio

### Command-Line Interface (CLI)

In the CLI, `ArgumentConfig` is directly parsed using `tyro.cli()`. This allows users to specify all parameters via command-line arguments.

```python
# inference.py
import tyro
from src.config.argument_config import ArgumentConfig

# set tyro theme
tyro.extras.set_accent_color("bright_cyan")
args = tyro.cli(ArgumentConfig)
```

Sources: [inference.py:37-39]()

### Gradio Web Interface

In the Gradio UI, `ArgumentConfig` is also parsed by `tyro.cli()` at startup [app.py:33](). However, many of its fields are then used to set default values or configure interactive components (e.g., sliders, checkboxes) within the Gradio interface. User interactions with these components dynamically update the corresponding parameters, which are then passed to the `GradioPipeline` for execution.

```python
# app.py
import tyro
import gradio as gr
from src.config.argument_config import ArgumentConfig

# set tyro theme
tyro.extras.set_accent_color("bright_cyan")
args = tyro.cli(ArgumentConfig)

# ... later in the code ...
# Example of a Gradio component using a default from ArgumentConfig
scale = gr.Number(value=args.scale, label="source crop scale", minimum=1.8, maximum=3.2, step=0.05)
```

Sources: [app.py:33](), [app.py:176]()

## `partial_fields` Utility

The `partial_fields` function [inference.py:17-18]() is a crucial helper that facilitates the creation of `InferenceConfig` and `CropConfig` instances from the broader `ArgumentConfig`. It selectively extracts only those fields from `ArgumentConfig` that are defined in the target configuration class.

```python
# inference.py
def partial_fields(target_class, kwargs):
    return target_class(**{k: v for k, v in kwargs.items() if hasattr(target_class, k)})

# ...
inference_cfg = partial_fields(InferenceConfig, args.__dict__)
crop_cfg = partial_fields(CropConfig, args.__dict__)
```

Sources: [inference.py:17-18](), [inference.py:53-54]()

---

# Page: InferenceConfig

# InferenceConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2025-01-01.md](assets/docs/changelog/2025-01-01.md)
- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_pipeline.py](src/live_portrait_pipeline.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)

</details>



## Purpose and Scope

This page documents the `InferenceConfig` dataclass, which encapsulates all model checkpoint paths, runtime configuration flags, and animation control parameters used during inference in LivePortrait. `InferenceConfig` is instantiated from `ArgumentConfig` (see [page 5.1](#5.1)) and passed to `LivePortraitWrapper` and `LivePortraitWrapperAnimal` to control model loading, device selection, precision settings, and animation behavior.

For information about the broader configuration system, see [ArgumentConfig (page 5.1)](#5.1) and [CropConfig (page 5.3)](#5.3).

---

## Overview

`InferenceConfig` is a dataclass defined in [src/config/inference_config.py]() that serves as the central configuration object for model inference. It contains:

1. **Model checkpoint paths** for both human and animal modes
2. **Runtime flags** controlling device, precision, and optimization
3. **Animation parameters** for controlling motion, retargeting, and output behavior
4. **Input/output specifications** for image dimensions and video format

The configuration is instantiated once during pipeline initialization and remains immutable throughout the animation process. It is accessed via `self.inference_cfg` in both `LivePortraitWrapper` and `LivePortraitPipeline`.

---

## Configuration Structure

### Model Checkpoint Paths

The `InferenceConfig` class defines checkpoint paths for five core neural network modules in human mode and their animal-specific counterparts:

| Module | Human Checkpoint | Animal Checkpoint | Purpose |
|--------|------------------|-------------------|---------|
| **F** (Appearance Feature Extractor) | `checkpoint_F` | `checkpoint_F_animal` | Extracts 3D appearance features from source image |
| **M** (Motion Extractor) | `checkpoint_M` | `checkpoint_M_animal` | Extracts keypoint and pose information from images |
| **W** (Warping Module) | `checkpoint_W` | `checkpoint_W_animal` | Warps feature maps based on keypoint transformations |
| **G** (SPADE Generator) | `checkpoint_G` | `checkpoint_G_animal` | Generates final animated frames from warped features |
| **S** (Stitching/Retargeting) | `checkpoint_S` | `checkpoint_S_animal` | Performs stitching and eye/lip retargeting |

All checkpoint paths are resolved relative to the repository root using the `make_abs_path()` utility. The animal model version can be switched via the `version_animals` field (currently set to `"_v1.1"`).

Sources: [src/config/inference_config.py:14-35]()

### Runtime Flags

The following boolean flags control inference behavior:

| Flag | Default | Purpose |
|------|---------|---------|
| `flag_use_half_precision` | `True` | Enable FP16 (half-precision) inference for faster computation |
| `flag_crop_driving_video` | `False` | Crop driving video to face region before processing |
| `flag_normalize_lip` | `True` | Normalize lip opening to neutral state before animation |
| `flag_source_video_eye_retargeting` | `False` | Apply eye retargeting when source is a video |
| `flag_eye_retargeting` | `False` | Enable eye retargeting during animation |
| `flag_lip_retargeting` | `False` | Enable lip retargeting during animation |
| `flag_stitching` | `True` | Apply stitching to blend keypoints smoothly |
| `flag_relative_motion` | `True` | Use relative motion (motion relative to first frame) vs. absolute motion |
| `flag_pasteback` | `True` | Paste animated face back onto original background |
| `flag_do_crop` | `True` | Crop source image/video to face region |
| `flag_do_rot` | `True` | Apply rotation transformations (currently unused) |
| `flag_force_cpu` | `False` | Force CPU inference (disables GPU/MPS) |
| `flag_do_torch_compile` | `False` | Enable `torch.compile()` optimization for warping and generation modules |

Sources: [src/config/inference_config.py:38-51]()

### Animation Control Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `driving_option` | `str` | `"pose-friendly"` | Animation mode: `"pose-friendly"` or `"expression-friendly"` |
| `driving_multiplier` | `float` | `1.0` | Scalar multiplier for motion magnitude (values > 1.0 amplify motion) |
| `driving_smooth_observation_variance` | `float` | `3e-7` | Smoothing strength for motion when source is a video; larger values produce smoother results |
| `animation_region` | `Literal["exp", "pose", "lip", "eyes", "all"]` | `"all"` | Which facial regions to animate: expression, pose, lips, eyes, or all |

Sources: [src/config/inference_config.py:52-57]()

### Input/Output Specifications

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `input_shape` | `Tuple[int, int]` | `(256, 256)` | Fixed input resolution for all neural network modules |
| `output_format` | `Literal['mp4', 'gif']` | `'mp4'` | Output video format |
| `output_fps` | `int` | `25` | Frames per second for output video |
| `crf` | `int` | `15` | Constant Rate Factor for video encoding (lower = higher quality) |
| `source_max_dim` | `int` | `1280` | Maximum dimension (height or width) for source image/video before processing |
| `source_division` | `int` | `2` | Ensure source dimensions are divisible by this value |

Sources: [src/config/inference_config.py:55-67]()

### Thresholds and Internal Parameters

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `lip_normalize_threshold` | `float` | `0.03` | Threshold for determining if lips are open during normalization |
| `source_video_eye_retargeting_threshold` | `float` | `0.18` | Threshold for eye retargeting when source is a video |
| `anchor_frame` | `int` | `0` | Reference frame index (currently unused) |
| `size_gif` | `int` | `256` | GIF output size (currently unused) |

Sources: [src/config/inference_config.py:60-71]()

### Pre-loaded Resources

Two fields are pre-loaded from disk resources:

| Field | Source | Purpose |
|-------|--------|---------|
| `mask_crop` | `mask_template.png` | Binary mask for cropped face region, used in paste-back operations |
| `lip_array` | `lip_array.pkl` | Neutral lip keypoint array, used as reference for lip normalization |

Sources: [src/config/inference_config.py:69-70]()

---

## Device and Precision Configuration

The `InferenceConfig` provides two fields for controlling hardware and precision:

- **`device_id`** (default: `0`): GPU device index when using CUDA
- **`flag_force_cpu`**: Force CPU-only inference, overriding GPU/MPS availability

Device selection logic is implemented in `LivePortraitWrapper.__init__()` [src/live_portrait_wrapper.py:27-41](), which reads these fields and determines the actual device:

```
if flag_force_cpu:
    device = 'cpu'
else:
    try Apple Silicon (MPS) first
    else CUDA GPU
```

Half-precision inference is controlled via `flag_use_half_precision` and is applied within the `inference_ctx()` context manager [src/live_portrait_wrapper.py:70-76]().

Sources: [src/config/inference_config.py:40](), [src/live_portrait_wrapper.py:27-76]()

---

## Integration with LivePortraitWrapper

`InferenceConfig` is passed to `LivePortraitWrapper.__init__()` and stored as `self.inference_cfg`. The wrapper uses it to:

1. **Load model checkpoints** [src/live_portrait_wrapper.py:44-61]()
2. **Determine device placement** [src/live_portrait_wrapper.py:32-41]()
3. **Apply torch.compile optimization** [src/live_portrait_wrapper.py:63-66]()
4. **Control inference precision** [src/live_portrait_wrapper.py:74-75]()
5. **Configure input/output shapes** [src/live_portrait_wrapper.py:88-89]()

The same `InferenceConfig` instance is also accessed throughout `LivePortraitPipeline.execute()` [src/live_portrait_pipeline.py:77-79]() to control animation behavior, retargeting, and output generation.

Sources: [src/live_portrait_wrapper.py:27-76](), [src/live_portrait_pipeline.py:37-39]()

---

## Configuration Flow Diagram

The following diagram shows how `InferenceConfig` is instantiated and used:

```mermaid
graph TD
    A["ArgumentConfig<br/>(Full CLI/UI parameters)"]
    B["partial_fields<br/>(Extract InferenceConfig fields)"]
    C["InferenceConfig<br/>(Model & runtime params)"]
    D["LivePortraitWrapper.__init__<br/>(inference_cfg)"]
    E["Load Checkpoints<br/>(F, M, W, G, S)"]
    F["Set Device<br/>(CPU/CUDA/MPS)"]
    G["Apply torch.compile<br/>(if flag_do_torch_compile)"]
    H["LivePortraitPipeline<br/>(uses inference_cfg)"]
    I["execute<br/>(Animation loop)"]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    C --> H
    H --> I
    I -->|reads inference_cfg| D

    style C fill:#f0f4c3
    style D fill:#fff3cd
    style H fill:#c8e6c9
```

Sources: [src/config/inference_config.py](), [src/live_portrait_wrapper.py:27-76](), [src/live_portrait_pipeline.py:37-39]()

---

## Code Entity Mapping

The following diagram maps configuration fields to their usage in the codebase:

```mermaid
graph LR
    subgraph "InferenceConfig Fields"
        CP["checkpoint_F<br/>checkpoint_M<br/>checkpoint_W<br/>checkpoint_G<br/>checkpoint_S"]
        RF["flag_use_half_precision<br/>flag_do_torch_compile<br/>flag_force_cpu<br/>device_id"]
        AP["flag_stitching<br/>flag_eye_retargeting<br/>flag_lip_retargeting<br/>flag_relative_motion<br/>animation_region"]
        IO["input_shape<br/>output_fps<br/>source_max_dim"]
    end

    subgraph "LivePortraitWrapper Methods"
        LM["load_model<br/>inference_ctx<br/>extract_feature_3d<br/>get_kp_info<br/>warp_decode"]
    end

    subgraph "LivePortraitPipeline Methods"
        PM["execute<br/>make_motion_template"]
    end

    CP --> LM
    RF --> LM
    AP --> PM
    IO --> PM

    style CP fill:#f0f4c3
    style RF fill:#f0f4c3
    style AP fill:#f0f4c3
    style IO fill:#f0f4c3
    style LM fill:#fff3cd
    style PM fill:#c8e6c9
```

Sources: [src/config/inference_config.py](), [src/live_portrait_wrapper.py](), [src/live_portrait_pipeline.py]()

---

## Human vs. Animal Mode Configuration

`InferenceConfig` supports both human and animal portrait animation through separate checkpoint paths:

**Human Mode** (default):
- Uses `checkpoint_F`, `checkpoint_M`, `checkpoint_W`, `checkpoint_G`, `checkpoint_S`
- Supports full feature set: stitching, eye retargeting, lip retargeting

**Animal Mode**:
- Uses `checkpoint_F_animal`, `checkpoint_M_animal`, `checkpoint_W_animal`, `checkpoint_G_animal`, `checkpoint_S_animal`
- Version controlled via `version_animals` field (currently `"_v1.1"`)
- Note: `checkpoint_S_animal` currently uses human stitching module as a temporary solution

The mode is selected at runtime by instantiating either `LivePortraitWrapper` or `LivePortraitWrapperAnimal` with the same `InferenceConfig` object. Both classes read the appropriate checkpoint paths based on their implementation.

Sources: [src/config/inference_config.py:20-35](), [src/live_portrait_wrapper.py:337-384]()

---

## Optimization Flags

### Half-Precision Inference

When `flag_use_half_precision=True`, the `inference_ctx()` context manager [src/live_portrait_wrapper.py:70-76]() enables `torch.autocast()` with `dtype=torch.float16`. This reduces memory usage and increases inference speed on GPUs that support FP16 (most modern NVIDIA and AMD GPUs).

The autocast context is applied to:
- `extract_feature_3d()` [src/live_portrait_wrapper.py:126]()
- `get_kp_info()` [src/live_portrait_wrapper.py:137]()
- `warp_decode()` [src/live_portrait_wrapper.py:283]()

Output tensors are explicitly converted back to float32 after inference to ensure numerical stability in downstream operations.

### torch.compile Optimization

When `flag_do_torch_compile=True`, the `warping_module` and `spade_generator` are wrapped with `torch.compile()` in max-autotune mode [src/live_portrait_wrapper.py:63-66](). This enables graph optimization and kernel fusion for faster inference on compatible hardware.

Error suppression is enabled via `torch._dynamo.config.suppress_errors = True` to gracefully fall back to eager execution if compilation fails.

Sources: [src/live_portrait_wrapper.py:70-76](), [src/live_portrait_wrapper.py:63-66]()

---

## Animation Region Control

The `animation_region` parameter controls which facial regions are animated:

| Value | Behavior |
|-------|----------|
| `"all"` | Animate pose, expression, eyes, and lips |
| `"pose"` | Animate only head pose (rotation and translation) |
| `"exp"` | Animate only facial expression (all keypoints except pose) |
| `"eyes"` | Animate only eye regions (indices 11, 13, 15, 16, 18) |
| `"lip"` | Animate only lip regions (indices 6, 12, 14, 17, 19, 20) |

This parameter is used extensively in `LivePortraitPipeline.execute()` [src/live_portrait_pipeline.py:219-384]() to selectively apply motion transformations during the animation loop.

Sources: [src/config/inference_config.py:57](), [src/live_portrait_pipeline.py:219-384]()

---

## Motion Control Parameters

### Relative vs. Absolute Motion

When `flag_relative_motion=True`, the animation applies motion *relative to the source image*. This means:
- Head pose changes are computed as differences from the first driving frame
- Expressions are added to the source expression rather than replacing it
- Results in more natural, source-preserving animations

When `False`, motion is applied absolutely from the driving video.

### Motion Smoothing

The `driving_smooth_observation_variance` parameter controls temporal smoothing when the source is a video. It is passed to the `smooth()` utility function [src/live_portrait_pipeline.py:215-239]() to reduce jitter in motion trajectories. Larger values produce smoother results but may lose fine motion details.

### Motion Amplification

The `driving_multiplier` parameter scales all motion by a constant factor [src/live_portrait_pipeline.py:439](). Values > 1.0 amplify motion, while values < 1.0 dampen it.

Sources: [src/config/inference_config.py:46, 52-54](), [src/live_portrait_pipeline.py:215-439]()

---

## Retargeting and Stitching Control

The following flags control post-processing of animated keypoints:

- **`flag_stitching`**: Applies the stitching module to blend source and driving keypoints smoothly [src/live_portrait_pipeline.py:406-437]()
- **`flag_eye_retargeting`**: Applies eye retargeting based on driving video eye closure ratios [src/live_portrait_pipeline.py:416-420]()
- **`flag_lip_retargeting`**: Applies lip retargeting based on driving video lip closure ratios [src/live_portrait_pipeline.py:421-425]()
- **`flag_normalize_lip`**: Normalizes lip opening to neutral state before animation [src/live_portrait_pipeline.py:259-263]()
- **`flag_source_video_eye_retargeting`**: Applies eye retargeting when source is a video [src/live_portrait_pipeline.py:297-304]()

These flags are checked in conditional branches throughout the animation loop to determine which post-processing operations to apply.

Sources: [src/config/inference_config.py:41-45](), [src/live_portrait_pipeline.py:259-437]()

---

## Paste-Back Configuration

When `flag_pasteback=True` and `flag_do_crop=True` and `flag_stitching=True`, the animated face is pasted back onto the original background using the `mask_crop` template [src/live_portrait_pipeline.py:181-183, 265-266, 444-450]().

The `mask_crop` field is pre-loaded from `mask_template.png` and defines the region of the cropped face to blend back. This preserves the original background and hair while replacing only the face region.

Sources: [src/config/inference_config.py:69](), [src/live_portrait_pipeline.py:181-183, 265-266, 444-450]()

---

# Page: CropConfig

# CropConfig

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/gradio/gradio_description_upload.md](assets/gradio/gradio_description_upload.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/config/crop_config.py](src/config/crop_config.py)
- [src/utils/cropper.py](src/utils/cropper.py)
- [src/utils/filter.py](src/utils/filter.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the `CropConfig` dataclass, which encapsulates all parameters controlling face detection, landmark extraction, and image/video cropping operations in LivePortrait. `CropConfig` is instantiated from user-provided arguments and passed to the `Cropper` class to configure how source and driving inputs are preprocessed before animation.

For information about the broader configuration system, see [Configuration System](#5). For details on how `CropConfig` is derived from user arguments, see [ArgumentConfig](#5.1). For information about the `Cropper` class that uses these parameters, see [Cropper Module](#6.2).

## Overview

`CropConfig` is a dataclass defined in [src/config/crop_config.py:1-36]() that centralizes all cropping-related parameters. It serves two primary functions:

1. **Model and Resource Paths**: Specifies locations of pretrained models (InsightFace, landmark detector, X-Pose for animals)
2. **Cropping Behavior**: Defines detection thresholds, scaling factors, and positional adjustments for face cropping

The configuration is used exclusively by the `Cropper` class during preprocessing to detect faces, extract landmarks, and crop images/videos to a standardized size before feeding them into the animation pipeline.

## Configuration Fields

The following table summarizes all fields in `CropConfig`:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `insightface_root` | `str` | `../../pretrained_weights/insightface` | Root directory for InsightFace model weights (face detection) |
| `landmark_ckpt_path` | `str` | `../../pretrained_weights/liveportrait/landmark.onnx` | Path to ONNX checkpoint for human landmark refinement |
| `xpose_config_file_path` | `str` | `../utils/dependencies/XPose/config_model/UniPose_SwinT.py` | Config file for X-Pose animal landmark detector |
| `xpose_embedding_cache_path` | `str` | `../utils/resources/clip_embedding` | Cache directory for X-Pose CLIP embeddings |
| `xpose_ckpt_path` | `str` | `../../pretrained_weights/liveportrait_animals/xpose.pth` | Checkpoint for X-Pose animal landmark model |
| `device_id` | `int` | `0` | GPU device ID for model inference |
| `flag_force_cpu` | `bool` | `False` | Force CPU-only inference (work in progress) |
| `det_thresh` | `float` | `0.1` | Detection confidence threshold for face detection |
| `dsize` | `int` | `512` | Output crop size (width and height in pixels) |
| `scale` | `float` | `2.3` | Scale factor for bounding box expansion; larger values produce smaller face crops |
| `vx_ratio` | `float` | `0` | Horizontal offset ratio for face position in crop (0 = centered, positive = right, negative = left) |
| `vy_ratio` | `float` | `-0.125` | Vertical offset ratio for face position in crop (positive = down, negative = up) |
| `max_face_num` | `int` | `0` | Maximum number of faces to detect; 0 means no limit |
| `flag_do_rot` | `bool` | `True` | Whether to apply rotation alignment during cropping |
| `animal_face_type` | `str` | `"animal_face_9"` | Animal landmark type: `"animal_face_9"` (9 points) or `"animal_face_68"` (68 points) |
| `scale_crop_driving_video` | `float` | `2.2` | Scale factor for driving video face cropping |
| `vx_ratio_crop_driving_video` | `float` | `0.0` | Horizontal offset for driving video crop |
| `vy_ratio_crop_driving_video` | `float` | `-0.1` | Vertical offset for driving video crop |
| `direction` | `str` | `"large-small"` | Face selection strategy when multiple faces detected |

Sources: [src/config/crop_config.py:1-36]()

## Relationship to ArgumentConfig

`CropConfig` is derived from `ArgumentConfig` using the `partial_fields` utility. The following fields from `ArgumentConfig` map to `CropConfig`:

| ArgumentConfig Field | CropConfig Field | Purpose |
|----------------------|------------------|---------|
| `det_thresh` | `det_thresh` | Face detection confidence threshold |
| `scale` | `scale` | Source image/video crop scale factor |
| `vx_ratio` | `vx_ratio` | Source horizontal offset |
| `vy_ratio` | `vy_ratio` | Source vertical offset |
| `flag_do_rot` | `flag_do_rot` | Enable rotation alignment |
| `scale_crop_driving_video` | `scale_crop_driving_video` | Driving video crop scale |
| `vx_ratio_crop_driving_video` | `vx_ratio_crop_driving_video` | Driving horizontal offset |
| `vy_ratio_crop_driving_video` | `vy_ratio_crop_driving_video` | Driving vertical offset |

Sources: [src/config/argument_config.py:39-50]()

## Usage in Cropper Initialization

The `Cropper` class accepts `CropConfig` as a keyword argument during initialization and uses it to configure face detection and landmark extraction:

```python
cropper = Cropper(
    crop_cfg=crop_config,
    image_type='human_face',  # or 'animal_face'
    device_id=0,
    flag_force_cpu=False,
    flag_use_half_precision=True
)
```

The `Cropper` then uses specific `CropConfig` fields:

- **Face Detection**: `det_thresh` is passed to InsightFace's `prepare()` method to set detection confidence
- **Landmark Paths**: `landmark_ckpt_path` initializes the human landmark refinement model
- **Animal Detection**: `xpose_config_file_path`, `xpose_ckpt_path`, and `xpose_embedding_cache_path` configure X-Pose for animal subjects
- **Cropping Parameters**: `dsize`, `scale`, `vx_ratio`, `vy_ratio`, `flag_do_rot` control how faces are extracted from images/videos

Sources: [src/utils/cropper.py:42-86]()

## Cropping Parameter Semantics

### Scale Factor

The `scale` parameter controls the ratio of the detected face bounding box to the final crop:

- **Larger scale** (e.g., 2.3): Produces a smaller face in the crop, with more surrounding context
- **Smaller scale** (e.g., 1.5): Produces a larger face in the crop, with less context

This is useful for controlling how much of the head and shoulders are included in the animation.

### Offset Ratios

The `vx_ratio` and `vy_ratio` parameters shift the face position within the crop:

- `vx_ratio = 0`: Face centered horizontally
- `vx_ratio > 0`: Face shifted right
- `vx_ratio < 0`: Face shifted left
- `vy_ratio = 0`: Face centered vertically
- `vy_ratio > 0`: Face shifted down
- `vy_ratio < 0`: Face shifted up (default is -0.125 to position face slightly higher)

### Rotation Alignment

When `flag_do_rot = True`, the cropper applies a rotation transformation to align the face based on detected landmarks. This ensures consistent face orientation across frames.

Sources: [src/utils/cropper.py:131-139]()

## Data Flow: CropConfig in the Pipeline

The following diagram illustrates how `CropConfig` flows through the system from user input to actual cropping operations:

```mermaid
graph LR
    A["ArgumentConfig<br/>(User Input)"] -->|partial_fields| B["CropConfig<br/>(Specialized Config)"]
    B -->|passed to| C["Cropper.__init__"]
    C -->|stored as| D["self.crop_cfg"]
    D -->|used in| E["crop_source_image"]
    D -->|used in| F["crop_source_video"]
    D -->|used in| G["crop_driving_video"]
    E -->|calls crop_image| H["Face Extraction"]
    F -->|calls crop_image| H
    G -->|calls crop_image_by_bbox| H
    H -->|produces| I["Cropped Face<br/>512x512"]
```

Sources: [src/config/argument_config.py:1-58](), [src/config/crop_config.py:1-36](), [src/utils/cropper.py:42-86]()

## Cropping Methods and CropConfig Usage

The `Cropper` class provides three main cropping methods, each using different subsets of `CropConfig`:

### crop_source_image()

Crops a single source image. Uses:
- `det_thresh`: Face detection threshold
- `dsize`, `scale`, `vx_ratio`, `vy_ratio`, `flag_do_rot`: Cropping parameters
- `landmark_ckpt_path`: Landmark refinement

Returns a dictionary with keys: `img_crop`, `img_crop_256x256`, `lmk_crop`, `lmk_crop_256x256`, `M_c2o` (transformation matrix).

Sources: [src/utils/cropper.py:93-151]()

### crop_source_video()

Crops a video sequence with landmark tracking. Uses same parameters as `crop_source_image()` but applies tracking across frames to maintain consistency.

Returns a dictionary with keys: `frame_crop_lst`, `lmk_crop_lst`, `M_c2o_lst`.

Sources: [src/utils/cropper.py:172-223]()

### crop_driving_video()

Crops driving video frames using a global bounding box computed from all frames. Uses:
- `scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`: Driving-specific offsets
- `dsize`: Output crop size

Returns a dictionary with keys: `frame_crop_lst`, `lmk_crop_lst`.

Sources: [src/utils/cropper.py:225-282]()

## Animal vs. Human Cropping

`CropConfig` supports both human and animal face cropping through the `animal_face_type` field:

| Mode | Detection Method | Landmark Type | Config Field |
|------|------------------|---------------|--------------|
| Human | InsightFace (RetinaFace) | 106 points (InsightFace) + refined | `landmark_ckpt_path` |
| Animal | X-Pose | 9 or 68 points | `animal_face_type`, `xpose_ckpt_path` |

When `image_type='animal_face'` is passed to `Cropper`, it initializes the X-Pose landmark runner using `xpose_config_file_path`, `xpose_ckpt_path`, and `xpose_embedding_cache_path` from `CropConfig`.

Sources: [src/utils/cropper.py:78-86](), [src/utils/cropper.py:115-128]()

## Configuration Instantiation Flow

The following diagram shows how `CropConfig` is instantiated and propagated through the system:

```mermaid
graph TD
    A["User CLI/UI Input"] -->|tyro.cli| B["ArgumentConfig"]
    B -->|extract fields| C["CropConfig Fields:<br/>det_thresh, scale,<br/>vx_ratio, vy_ratio,<br/>flag_do_rot, etc."]
    C -->|construct| D["CropConfig Instance"]
    D -->|pass to| E["Cropper.__init__<br/>crop_cfg=crop_config"]
    E -->|store| F["self.crop_cfg"]
    F -->|access in| G["crop_source_image<br/>crop_source_video<br/>crop_driving_video"]
    G -->|use parameters| H["Face Detection<br/>Landmark Extraction<br/>Image Cropping"]
```

Sources: [src/config/argument_config.py:1-58](), [src/config/crop_config.py:1-36](), [src/utils/cropper.py:42-92]()

## Default Values and Tuning

The default `CropConfig` values are optimized for typical human portrait animation:

- `det_thresh = 0.1`: Conservative threshold to catch most faces
- `scale = 2.3`: Produces moderate face size with shoulder context
- `vy_ratio = -0.125`: Positions face slightly higher for better head room
- `dsize = 512`: Standard crop resolution for model input
- `flag_do_rot = True`: Ensures consistent face orientation

For animal subjects or specific use cases, these parameters can be adjusted via `ArgumentConfig` fields, which are then propagated to `CropConfig`.

Sources: [src/config/crop_config.py:14-35]()

---

# Page: Utility Modules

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

# Page: Video Processing Utilities

# Video Processing Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/video.py](src/utils/video.py)

</details>



## Purpose and Scope

This page documents the video processing utilities provided by the LivePortrait system, specifically the functions and classes in `src/utils/video.py`. These utilities handle essential video manipulation tasks including frame-to-video conversion, audio-video merging, frame concatenation, FPS detection and modification, and audio stream detection. These functions support the core animation pipeline by enabling video input/output operations and audio synchronization.

For information about face detection and image cropping, see [Cropper Module](#6.2). For information about the overall animation pipeline that uses these utilities, see [Core Animation Pipeline](#4).

## Overview of Video Processing Functions

The `src/utils/video.py` module provides a collection of functions that wrap FFmpeg/FFprobe functionality and use the `imageio` library for video I/O operations. The module is organized into several functional categories:

1. **Video Creation**: Converting image sequences to video files
2. **Audio Handling**: Detecting audio streams and merging audio with video
3. **Frame Operations**: Concatenating frames for side-by-side visualization
4. **FPS Management**: Detecting and modifying video frame rates
5. **Format Conversion**: Converting videos to GIF format

All functions that invoke FFmpeg commands use the `exec_cmd()` helper function [src/utils/video.py:21-22](), which wraps `subprocess.run()` with shell execution enabled.

Sources: [src/utils/video.py]()

## Core Functions

### Image Sequence to Video Conversion

The `images2video()` function [src/utils/video.py:25-47]() converts a list of image arrays into a video file using the `imageio` library. This is the primary method for generating output videos from the animation pipeline.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `images` | list | — | List of image arrays (numpy arrays) to write |
| `wfp` | str | — | Output file path for the video |
| `fps` | int | 30 | Frames per second for the output video |
| `format` | str | 'mp4' | Video container format |
| `codec` | str | 'libx264' | Video codec for encoding |
| `quality` | int | None | Video quality parameter |
| `pixelformat` | str | 'yuv420p' | Pixel format for the video |
| `image_mode` | str | 'rgb' | Color space of input images ('rgb' or 'bgr') |
| `macro_block_size` | int | 2 | Macro block size for encoding |
| `crf` | int | 18 | Constant rate factor (quality; lower is better) |

The function iterates through the image list and appends each frame to the video writer. If `image_mode` is 'bgr', the function automatically converts to RGB before writing [src/utils/video.py:42-45]().

Sources: [src/utils/video.py:25-47]()

### VideoWriter Class

The `VideoWriter` class [src/utils/video.py:105-130]() provides a stateful interface for writing video frames incrementally, useful when frames are generated on-the-fly rather than pre-computed as a list.

| Method | Purpose |
|--------|---------|
| `__init__(**kwargs)` | Initialize the writer with video parameters (fps, wfp, format, codec, etc.) |
| `write(image)` | Append a single image frame to the video |
| `close()` | Finalize and close the video file |

The class accepts the same keyword arguments as `images2video()` and manages an internal `imageio` writer instance.

Sources: [src/utils/video.py:105-130]()

### FPS Detection and Modification

The `get_fps()` function [src/utils/video.py:138-148]() detects the frame rate of an existing video file using OpenCV's `VideoCapture` API. If FPS detection fails or returns 0, it falls back to a default value (25 fps by default).

The `change_video_fps()` function [src/utils/video.py:133-135]() modifies the FPS of a video file by re-encoding it with FFmpeg. This is useful for synchronizing output video FPS with the driving video FPS, as mentioned in the changelog [assets/docs/changelog/2024-07-10.md:8]().

```
change_video_fps(input_file, output_file, fps=20, codec='libx264', crf=12)
```

Sources: [src/utils/video.py:133-148]()

### Audio Stream Detection

The `has_audio_stream()` function [src/utils/video.py:151-186]() checks whether a video file contains an audio stream using FFprobe. This function is critical for determining whether audio needs to be extracted and merged with the output video.

The function:
1. Returns `False` immediately if the input path is a directory
2. Constructs an FFprobe command to query audio streams
3. Executes the command and checks for non-empty output
4. Returns `False` if FFprobe is not installed or an error occurs

Sources: [src/utils/video.py:151-186]()

### Audio-Video Merging

The `add_audio_to_video()` function [src/utils/video.py:189-206]() merges an audio stream from one video file into a silent video file, producing a final output video with synchronized audio and video.

```
add_audio_to_video(silent_video_path, audio_video_path, output_video_path)
```

The function uses FFmpeg with the following strategy:
- Maps video stream from `silent_video_path` (`-map 0:v`)
- Maps audio stream from `audio_video_path` (`-map 1:a`)
- Copies video codec without re-encoding (`-c:v copy`)
- Uses AAC audio codec (`-c:a aac`)
- Trims to the shorter of the two inputs (`-shortest`)

This approach is efficient because it avoids re-encoding the video stream.

Sources: [src/utils/video.py:189-206]()

### Legacy Audio-Video Merging

The `merge_audio_video()` function [src/utils/video.py:67-73]() is a simpler alternative that merges audio and video using FFmpeg. It differs from `add_audio_to_video()` in that it uses AAC audio codec and copies the video codec without re-encoding.

Sources: [src/utils/video.py:67-73]()

### Frame Concatenation

The `concat_frames()` function [src/utils/video.py:84-102]() horizontally concatenates multiple image sequences for visualization purposes. This is typically used to display the driving video, source image, and generated output side-by-side.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `driving_image_lst` | list or None | List of driving video frames (can be None) |
| `source_image_lst` | list | List of source image frames |
| `I_p_lst` | list | List of generated/animated frames |

The function:
1. Resizes all images to match the height and width of the generated frames
2. If `driving_image_lst` is None, concatenates source and generated frames horizontally
3. If `driving_image_lst` is provided, concatenates driving, source, and generated frames horizontally

Sources: [src/utils/video.py:84-102]()

### Video to GIF Conversion

The `video2gif()` function [src/utils/video.py:50-64]() converts a video file to an animated GIF using FFmpeg's palette generation approach. This two-step process ensures better color quality in the output GIF.

```
video2gif(video_fp, fps=30, size=256)
```

The function:
1. Generates a color palette from the video using `palettegen` filter
2. Uses the palette to encode the GIF with `paletteuse` filter
3. Applies Lanczos scaling and FPS adjustment

Sources: [src/utils/video.py:50-64]()

### Blending Utility

The `blend()` function [src/utils/video.py:76-81]() blends an image with a background color using a mask. This is a utility function for compositing operations.

```
blend(img, mask, background_color=(255, 255, 255))
```

The function applies the mask as an alpha channel, blending the image with the specified background color.

Sources: [src/utils/video.py:76-81]()

### Bounding Box Intersection

The `bb_intersection_over_union()` function [src/utils/video.py:209-218]() computes the Intersection over Union (IoU) metric between two bounding boxes. This utility is used for spatial analysis operations.

Sources: [src/utils/video.py:209-218]()

## Integration with the Animation Pipeline

The video processing utilities are invoked at multiple stages of the animation pipeline:

```mermaid
graph LR
    A["LivePortraitPipeline<br/>or<br/>LivePortraitPipelineAnimal"]
    B["get_fps()"]
    C["has_audio_stream()"]
    D["images2video()"]
    E["concat_frames()"]
    F["add_audio_to_video()"]
    G["Output Video"]
    
    A -->|Detect driving<br/>video FPS| B
    A -->|Check for audio<br/>in driving video| C
    A -->|Generate frames<br/>from animation| D
    A -->|Optional: Create<br/>side-by-side view| E
    D -->|Silent video| F
    C -->|If audio exists| F
    F --> G
    E -->|Concatenated frames| D
```

**Diagram: Video Processing Integration in Animation Pipeline**

Sources: [src/utils/video.py](), [assets/docs/changelog/2024-07-10.md:8]()

## Dependencies and Requirements

The video processing module requires external tools and libraries:

| Dependency | Purpose | Installation |
|------------|---------|--------------|
| FFmpeg | Video encoding and format conversion | `ffmpeg` executable in PATH |
| FFprobe | Video stream inspection | `ffprobe` executable in PATH |
| imageio | Image I/O and video writing | Python package |
| OpenCV (cv2) | Video FPS detection | Python package |
| NumPy | Array operations | Python package |

FFmpeg and FFprobe must be installed separately on the system. On Windows, this requires manual installation; on Linux/macOS, they can typically be installed via package managers. See [assets/docs/changelog/2024-07-10.md:8]() for platform-specific notes.

Sources: [src/utils/video.py:1-18](), [assets/docs/changelog/2024-07-10.md:8]()

## Error Handling

The module implements graceful error handling for missing dependencies:

- `has_audio_stream()` returns `False` if FFprobe is not installed, with a logged warning
- `get_fps()` falls back to a default FPS value if detection fails
- `exec_cmd()` raises `subprocess.CalledProcessError` if FFmpeg commands fail, which is caught and logged in `add_audio_to_video()`

Sources: [src/utils/video.py:138-186]()

## Usage Example

A typical workflow for generating an animated video with audio:

```
1. Detect FPS of driving video:
   fps = get_fps(driving_video_path)

2. Check for audio in driving video:
   has_audio = has_audio_stream(driving_video_path)

3. Generate animated frames (from animation pipeline)
   animated_frames = [...]

4. Convert frames to video:
   images2video(animated_frames, output_video_path, fps=fps)

5. If audio exists, merge it:
   if has_audio:
       add_audio_to_video(output_video_path, driving_video_path, final_output_path)
```

Sources: [src/utils/video.py](), [assets/docs/changelog/2024-07-10.md:8]()

---

# Page: Cropper Module

# Cropper Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/argument_config.py](src/config/argument_config.py)
- [src/utils/animal_landmark_runner.py](src/utils/animal_landmark_runner.py)
- [src/utils/cropper.py](src/utils/cropper.py)
- [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu](src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu)
- [src/utils/video.py](src/utils/video.py)

</details>



The `Cropper` module is responsible for detecting faces, extracting facial landmarks, and cropping images or video frames to focus on the detected faces. This preprocessing step is crucial for both human and animal portrait animation, ensuring that the core animation models receive appropriately aligned and sized inputs.

This document details the functionality of the `Cropper` class, its initialization, and its methods for processing source images, source videos, and driving videos. For information on the configuration parameters that control the cropping behavior, see [CropConfig](#5.3).

## 6.2.1. Cropper Class Overview

The `Cropper` class, defined in [src/utils/cropper.py](), encapsulates the logic for face detection, landmark extraction, and image cropping. It supports both human and animal subjects by integrating different landmark detection mechanisms.

### 6.2.1.1. Class Definition

```python
class Cropper(object):
    def __init__(self, **kwargs) -> None:
        # ... initialization logic ...

    def update_config(self, user_args):
        # ... config update logic ...

    def crop_source_image(self, img_rgb_: np.ndarray, crop_cfg: CropConfig):
        # ... source image cropping logic ...

    def calc_lmk_from_cropped_image(self, img_rgb_, **kwargs):
        # ... landmark calculation from cropped image logic ...

    def crop_source_video(self, source_rgb_lst, crop_cfg: CropConfig, **kwargs):
        # ... source video cropping logic ...

    def crop_driving_video(self, driving_rgb_lst, **kwargs):
        # ... driving video cropping logic ...

    def calc_lmks_from_cropped_video(self, driving_rgb_crop_lst, **kwargs):
        # ... landmark calculation from cropped video logic ...
```
Sources: [src/utils/cropper.py:41-312]()

### 6.2.1.2. Initialization (`__init__`)

The `Cropper` class is initialized with configuration parameters, primarily from `CropConfig`, and sets up the necessary face detection and landmark extraction models.

**Key Initialization Steps:**
*   **Configuration Loading**: Retrieves `CropConfig` and `image_type` (e.g., 'human_face', 'animal_face') from `kwargs`.
*   **Device Setup**: Determines the appropriate device (`cpu`, `cuda`, or `mps`) based on system availability and `flag_force_cpu`.
*   **Human Face Analysis**: Initializes `FaceAnalysisDIY` for human face detection and 106-point landmark extraction. This uses InsightFace models.
    *   `self.face_analysis_wrapper`: An instance of `FaceAnalysisDIY` [src/utils/cropper.py:64-68]().
    *   `self.face_analysis_wrapper.prepare()`: Prepares the detector with `ctx_id`, `det_size`, and `det_thresh` [src/utils/cropper.py:68]().
    *   `self.face_analysis_wrapper.warmup()`: Warms up the detector [src/utils/cropper.py:69]().
*   **Human Landmark Runner**: Initializes `HumanLandmark` for further processing of human landmarks.
    *   `self.human_landmark_runner`: An instance of `HumanLandmark` [src/utils/cropper.py:71-75]().
    *   `self.human_landmark_runner.warmup()`: Warms up the landmark runner [src/utils/cropper.py:76]().
*   **Animal Landmark Runner (Conditional)**: If `image_type` is 'animal_face', it initializes `XPoseRunner` for animal landmark detection.
    *   `self.animal_landmark_runner`: An instance of `XPoseRunner` [src/utils/cropper.py:80-85]().
    *   `self.animal_landmark_runner.warmup()`: Warms up the animal landmark runner [src/utils/cropper.py:86]().

**Diagram: Cropper Initialization Flow**
```mermaid
graph TD
    A[Cropper.__init__] --> B{Determine Device};
    B --> C{Is flag_force_cpu?};
    C -- Yes --> D[device="cpu", providers=["CPUExecutionProvider"]];
    C -- No --> E{Is MPS available?};
    E -- Yes --> F[device="mps", providers=["CPUExecutionProvider"]];
    E -- No --> G[device="cuda", providers=["CUDAExecutionProvider"]];
    D --> H[FaceAnalysisDIY(buffalo_l, providers)];
    F --> H;
    G --> H;
    H --> I[face_analysis_wrapper.prepare(det_thresh)];
    I --> J[face_analysis_wrapper.warmup()];
    J --> K[HumanLandmark(ckpt_path, onnx_provider, device_id)];
    K --> L[human_landmark_runner.warmup()];
    L --> M{Is image_type == "animal_face"?};
    M -- Yes --> N[XPoseRunner(model_config_path, ...)];
    N --> O[animal_landmark_runner.warmup()];
    M -- No --> P[Initialization Complete];
    O --> P;
```
Sources: [src/utils/cropper.py:41-87]()

## 6.2.2. Core Cropping Methods

The `Cropper` class provides several methods for processing different types of input.

### 6.2.2.1. `crop_source_image`

This method processes a single source image to detect a face, extract landmarks, and crop the image.

**Input**:
*   `img_rgb_`: A NumPy array representing the RGB image.
*   `crop_cfg`: An instance of `CropConfig` containing cropping parameters.

**Process**:
1.  Converts the image to BGR format for `FaceAnalysisDIY`.
2.  **Human Face**: If `image_type` is "human_face", it uses `self.face_analysis_wrapper.get()` to detect faces and extract 106 landmarks [src/utils/cropper.py:98-114](). If multiple faces are detected, it selects one based on `crop_cfg.direction`. The 106 landmarks are then refined by `self.human_landmark_runner.run()` [src/utils/cropper.py:144]().
3.  **Animal Face**: If `image_type` is "animal_face", it converts the image to PIL format and uses `self.animal_landmark_runner.run()` to detect animal landmarks [src/utils/cropper.py:116-128]().
4.  Calls `crop_image()` to perform the actual cropping based on the detected landmarks and `crop_cfg` parameters (e.g., `scale`, `vx_ratio`, `vy_ratio`, `flag_do_rot`) [src/utils/cropper.py:131-139]().
5.  Resizes the cropped image to 256x256 and scales the landmarks accordingly for network input [src/utils/cropper.py:142-147]().

**Output**: A dictionary containing:
*   `img_crop`: The cropped image.
*   `lmk_crop`: Landmarks in the cropped image space.
*   `M_c2o`: The transformation matrix from cropped to original space.
*   `img_crop_256x256`: The 256x256 resized cropped image.
*   `lmk_crop_256x256`: Landmarks scaled to the 256x256 cropped image space.

Sources: [src/utils/cropper.py:93-151]()

### 6.2.2.2. `crop_source_video`

This method processes a list of RGB frames from a source video, tracking faces and cropping each frame.

**Input**:
*   `source_rgb_lst`: A list of NumPy arrays, each representing an RGB frame.
*   `crop_cfg`: An instance of `CropConfig`.

**Process**:
1.  Iterates through each frame in `source_rgb_lst`.
2.  For the first frame or if tracking is lost (`trajectory.start == -1`), it performs face detection using `self.face_analysis_wrapper.get()` and `self.human_landmark_runner.run()` similar to `crop_source_image` [src/utils/cropper.py:177-191]().
3.  For subsequent frames, it uses `self.human_landmark_runner.run()` with the landmarks from the previous frame to track the face, assuming continuous motion [src/utils/cropper.py:195]().
4.  Appends the detected/tracked landmarks to `trajectory.lmk_lst`.
5.  Crops each frame using `crop_image()` and stores the 256x256 cropped image, scaled landmarks, and transformation matrix in the `Trajectory` object [src/utils/cropper.py:201-217]().

**Output**: A dictionary containing lists of:
*   `frame_crop_lst`: 256x256 cropped frames.
*   `lmk_crop_lst`: Landmarks in the 256x256 cropped frame space.
*   `M_c2o_lst`: Transformation matrices for each frame.

Sources: [src/utils/cropper.py:172-223]()

### 6.2.2.3. `crop_driving_video`

This method processes a list of RGB frames from a driving video. It focuses on extracting landmarks and bounding boxes, then applies a global average bounding box for consistent cropping across the video.

**Input**:
*   `driving_rgb_lst`: A list of NumPy arrays, each representing an RGB frame.

**Process**:
1.  Iterates through each frame in `driving_rgb_lst`.
2.  Similar to `crop_source_video`, it detects/tracks faces and extracts landmarks using `self.face_analysis_wrapper.get()` and `self.human_landmark_runner.run()` [src/utils/cropper.py:230-247]().
3.  For each frame, it calculates a bounding box from the landmarks using `parse_bbox_from_landmark()` with specific driving video cropping parameters (`scale_crop_driving_video`, `vx_ratio_crop_driving_video`, `vy_ratio_crop_driving_video`) from `self.crop_cfg` [src/utils/cropper.py:250-255]().
4.  After processing all frames, it calculates a `global_bbox` by averaging all individual frame bounding boxes using `average_bbox_lst()` [src/utils/cropper.py:265](). This ensures consistent cropping throughout the driving video.
5.  Finally, it re-crops each frame using `crop_image_by_bbox()` based on this `global_bbox` [src/utils/cropper.py:267-275]().

**Output**: A dictionary containing lists of:
*   `frame_crop_lst`: Cropped frames.
*   `lmk_crop_lst`: Landmarks in the cropped frame space.

Sources: [src/utils/cropper.py:225-282]()

## 6.2.3. Configuration Update

The `update_config` method allows for dynamic modification of the `Cropper`'s internal `CropConfig` parameters. This is useful for applying user-defined settings from the CLI or Gradio UI.

```python
    def update_config(self, user_args):
        for k, v in user_args.items():
            if hasattr(self.crop_cfg, k):
                setattr(self.crop_cfg, k, v)
```
Sources: [src/utils/cropper.py:89-92]()

This method iterates through a dictionary of `user_args` and updates the corresponding attributes in `self.crop_cfg` if they exist. This ensures that the cropping behavior can be adjusted without re-initializing the entire `Cropper` object.

## 6.2.4. Trajectory Data Structure

The `Trajectory` dataclass [src/utils/cropper.py:28-39]() is used internally by the `Cropper` to store intermediate results during video processing, such as lists of landmarks, bounding boxes, and transformation matrices for each frame. This helps in maintaining state across frames for tracking and consistent cropping.

## 6.2.5. Integration with LivePortrait Pipeline

The `Cropper` module plays a vital role in the overall LivePortrait pipeline. As shown in [Diagram 3: Data Flow for Animation (Human Mode Example)](#diagram-3-data-flow-for-animation-human-mode-example) on page [4](#4), the `Cropper.crop_source_image/video` and `Cropper.crop_driving_video` methods are the first steps in processing raw input media. The outputs of the `Cropper` (cropped images/videos and their corresponding landmarks) are then passed to the `LivePortraitWrapper` for feature extraction and animation.

**Diagram: Cropper's Role in the LivePortrait Pipeline**
```mermaid
graph TD
    A[Raw Source Image/Video] --> B{Cropper.crop_source_image/video};
    C[Raw Driving Video] --> D{Cropper.crop_driving_video};
    B --> E["Cropped Source (img_crop_256x256, lmk_crop_256x256, M_c2o)"];
    D --> F["Cropped Driving (frame_crop_lst, lmk_crop_lst)"];
    E --> G[LivePortraitWrapper.prepare_source/videos];
    F --> G;
    G --> H[Core Animation Logic];
```
Sources: [src/utils/cropper.py]()

## 6.2.6. Dependencies

The `Cropper` module relies on several external and internal components:

*   **`CropConfig`**: Provides configuration parameters for cropping [src/config/crop_config.py]().
*   **`FaceAnalysisDIY`**: A wrapper around InsightFace for human face detection and 106-point landmark extraction [src/utils/face_analysis_diy.py]().
*   **`HumanLandmark`**: Further processes human landmarks [src/utils/human_landmark_runner.py]().
*   **`XPoseRunner`**: Used for animal face detection and landmark extraction, leveraging the X-Pose model [src/utils/animal_landmark_runner.py]().
*   **`crop` utilities**: Functions like `crop_image`, `crop_image_by_bbox`, `parse_bbox_from_landmark`, and `average_bbox_lst` from [src/utils/crop.py]() for image manipulation.
*   **`OpenCV` (`cv2`)**: Used for image processing operations like resizing and color space conversion.
*   **`torch`**: For device management and potentially for model inference in `XPoseRunner`.
*   **`numpy`**: For array manipulations.

Sources: [src/utils/cropper.py:12-23](), [src/utils/cropper.py:64-86]()

---

# Page: Animal Landmark Runner (X-Pose)

# Animal Landmark Runner (X-Pose)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [src/utils/animal_landmark_runner.py](src/utils/animal_landmark_runner.py)
- [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu](src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu)

</details>



This document details the `XPoseRunner` class, its integration with the X-Pose model for animal landmark detection, and the underlying CUDA-accelerated `MultiScaleDeformableAttention` operation. This component is crucial for enabling the animal animation capabilities within LivePortrait. For information on the general `Cropper` module that utilizes this runner, see [Cropper Module](#6.2).

## Purpose and Scope

The primary purpose of the `XPoseRunner` is to provide robust and efficient keypoint detection for animal subjects. Unlike human subjects which often rely on dedicated face detection models, animal animation in LivePortrait leverages the X-Pose model to identify and localize keypoints on various animal faces. This document covers the initialization, configuration, and operational flow of `XPoseRunner`, including its dependency on a custom CUDA operation for performance.

## XPoseRunner Overview

The `XPoseRunner` class [src/utils/animal_landmark_runner.py:25-139]() is responsible for loading the X-Pose model, preparing input images, and executing the keypoint detection inference. It handles the necessary preprocessing and postprocessing steps to extract animal landmarks.

### Class Definition and Initialization

The `XPoseRunner` is initialized with paths to the X-Pose model configuration and checkpoint, along with optional parameters for caching embeddings and specifying the device.

```python
class XPoseRunner(object):
    def __init__(self, model_config_path, model_checkpoint_path, embeddings_cache_path=None, cpu_only=False, **kwargs):
        # ... initialization logic ...
```

**Parameters:**
*   `model_config_path`: Path to the X-Pose model configuration file.
*   `model_checkpoint_path`: Path to the X-Pose model's pretrained weights.
*   `embeddings_cache_path`: Path to cached CLIP embeddings used by X-Pose.
*   `cpu_only`: Boolean flag to force CPU inference, overriding GPU availability.
*   `kwargs`: Additional arguments, including `device_id` and `flag_use_half_precision`.

During initialization, the `load_animal_model` method [src/utils/animal_landmark_runner.py:42-49]() is called to load the X-Pose model architecture and weights. It also attempts to load pre-computed CLIP embeddings for 9 and 68 keypoint configurations from the specified `embeddings_cache_path` [src/utils/animal_landmark_runner.py:33-40]().

Sources:
*   [src/utils/animal_landmark_runner.py:25-139]()

### Model Loading and Configuration

The `load_animal_model` method [src/utils/animal_landmark_runner.py:42-49]() uses the `Config` utility from X-Pose to parse the model configuration and `build_model` to instantiate the model. Model weights are loaded using `torch.load`, and the state dictionary is cleaned using `clean_state_dict` [src/utils/animal_landmark_runner.py:48]() to ensure compatibility.

Sources:
*   [src/utils/animal_landmark_runner.py:42-49]()
*   [src/utils/animal_landmark_runner.py:19]()

### Input Preprocessing

The `load_image` method [src/utils/animal_landmark_runner.py:51-59]() prepares the input image for the X-Pose model. It converts the image to RGB, resizes it to a fixed dimension (800 pixels on the shortest side), and normalizes its pixel values using standard ImageNet statistics.

Sources:
*   [src/utils/animal_landmark_runner.py:51-59]()
*   [src/utils/animal_landmark_runner.py:18]()

### Keypoint Detection (`get_unipose_output`)

The core inference logic resides in the `get_unipose_output` method [src/utils/animal_landmark_runner.py:61-104](). This method takes the preprocessed image, instance text prompts (e.g., 'cat', 'dog'), keypoint text prompts (e.g., 'eye', 'nose'), and confidence thresholds as input.

1.  **Embedding Selection**: It selects the appropriate pre-cached CLIP embeddings (`ins_text_embeddings` and `kpt_text_embeddings`) based on the number of keypoints requested (9 or 68).
2.  **Target Construction**: A `target` dictionary is constructed, containing the instance and keypoint text prompts, and their corresponding embeddings. This `target` is passed to the X-Pose model.
3.  **Inference**: The X-Pose model performs inference in `no_grad` context, optionally using half-precision (`torch.float16`) if `flag_use_half_precision` is enabled.
4.  **Output Filtering**: The raw outputs (`pred_logits`, `pred_boxes`, `pred_keypoints`) are filtered based on `box_threshold` and Non-Maximum Suppression (NMS) using `IoU_threshold` to refine the detected boxes and keypoints.

Sources:
*   [src/utils/animal_landmark_runner.py:61-104]()
*   [src/utils/animal_landmark_runner.py:14]()

### Execution Flow (`run`)

The `run` method [src/utils/animal_landmark_runner.py:106-129]() orchestrates the entire keypoint detection process:

1.  **Keypoint Dictionary Lookup**: It determines the specific keypoint configuration (`keypoint_text_prompt` and `keypoint_skeleton`) based on the provided `keypoint_text_example` or `instance_text_prompt`. Defaulting to `animal` if no specific match is found. These configurations are defined in `src/utils/dependencies/XPose/predefined_keypoints.py`.
2.  **Image Loading**: Calls `self.load_image` to preprocess the input image.
3.  **Keypoint Inference**: Calls `self.get_unipose_output` to obtain filtered bounding boxes and keypoints.
4.  **Coordinate Transformation**: Transforms the normalized keypoint coordinates back to the original image's pixel dimensions.

The method returns a NumPy array of `(x, y)` coordinates for the detected keypoints.

Sources:
*   [src/utils/animal_landmark_runner.py:106-129]()
*   [src/utils/dependencies/XPose/predefined_keypoints.py]()

### Warmup

The `warmup` method [src/utils/animal_landmark_runner.py:131-139]() performs a dummy run of the `XPoseRunner` to pre-load models and compile CUDA kernels, reducing the latency of the first actual inference call.

Sources:
*   [src/utils/animal_landmark_runner.py:131-139]()

## Integration with X-Pose and MultiScaleDeformableAttention

The `XPoseRunner` relies on the X-Pose model, which in turn utilizes a custom CUDA operation called `MultiScaleDeformableAttention`. This operation is critical for the efficiency and performance of the X-Pose model, especially on GPU.

### Building MultiScaleDeformableAttention

As noted in the changelog [assets/docs/changelog/2024-08-02.md:29-33](), the `MultiScaleDeformableAttention` operation needs to be explicitly built. This is typically done by navigating to `src/utils/dependencies/XPose/models/UniPose/ops` and running `python setup.py build install`. This compilation step creates the necessary CUDA kernels for the operation.

### CUDA Implementation

The core of `MultiScaleDeformableAttention` is implemented in CUDA C++ files, such as `src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu`. This file contains the CUDA kernels for both the forward and backward passes of the deformable attention mechanism.

**Diagram: XPoseRunner and MultiScaleDeformableAttention Interaction**

```mermaid
graph TD
    A[XPoseRunner.run()] --> B[XPoseRunner.get_unipose_output()]
    B --> C["X-Pose Model (build_model)"]
    C --> D["MultiScaleDeformableAttention<br/>(CUDA OP)"]
    D -- "Forward Pass" --> E["ms_deform_attn_cuda_forward<br/>(ms_deform_attn_cuda.cu)"]
    E --> C
    C --> B
    B --> A
    style A fill:#c8e6c9
    style B fill:#fff3cd
    style C fill:#e1f5ff
    style D fill:#ffccbc
    style E fill:#d1c4e9
```
Title: "XPoseRunner and MultiScaleDeformableAttention Interaction"

This diagram illustrates how `XPoseRunner` invokes the X-Pose model, which then leverages the `MultiScaleDeformableAttention` CUDA operation for efficient processing.

Sources:
*   [src/utils/dependencies/XPose/models/UniPose/ops/src/cuda/ms_deform_attn_cuda.cu]()
*   [assets/docs/changelog/2024-08-02.md:29-33]()

## Limitations

It is important to note that the animal mode, and by extension the `XPoseRunner`, currently has certain limitations:
*   **No Stitching and Retargeting**: As mentioned in the changelog [assets/docs/changelog/2024-08-02.md:21-22](), the stitching and retargeting modules are not trained for the animal model due to technical issues. Users are advised to disable stitching using `--no_flag_stitching`.
*   **Non-commercial Use**: The X-Pose model itself is licensed for Non-commercial Scientific Research Purposes only [assets/docs/changelog/2024-08-02.md:46-47](). Users intending commercial use should replace this detector with an alternative.

Sources:
*   [assets/docs/changelog/2024-08-02.md:21-22]()
*   [assets/docs/changelog/2024-08-02.md:46-47]()

---

# Page: Performance and Optimization

# Performance and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [readme.md](readme.md)
- [readme_zh_cn.md](readme_zh_cn.md)
- [speed.py](speed.py)
- [src/config/inference_config.py](src/config/inference_config.py)
- [src/live_portrait_wrapper.py](src/live_portrait_wrapper.py)

</details>



This document outlines the various strategies implemented in LivePortrait to enhance performance and optimize inference speed. It covers techniques such as half-precision inference, `torch.compile` for model optimization, and the use of motion templates. For details on the overall system architecture and data flow, refer to [Core Animation Pipeline](#4).

## 1. Half-Precision Inference

LivePortrait supports half-precision (FP16) inference, which can significantly reduce memory usage and speed up computations on compatible hardware (e.g., NVIDIA GPUs). This is controlled by the `flag_use_half_precision` parameter in the `InferenceConfig` [src/config/inference_config.py:38]().

When `flag_use_half_precision` is set to `True`, models are loaded and computations are performed using `torch.float16` where possible. This is managed by `torch.autocast` within the `LivePortraitWrapper.inference_ctx()` method [src/live_portrait_wrapper.py:70-76]().

**Usage:**
Half-precision inference is enabled by default. To disable it, for example, if encountering issues like a "black box problem" as noted in the changelog [assets/docs/changelog/2024-07-10.md:21-23](), you can set the flag to `False`:

```bash
python inference.py --no_flag_use_half_precision
```

**Considerations:**
*   **Compatibility:** Half-precision inference is most effective on NVIDIA GPUs with Tensor Cores. While it may work on other devices, performance gains might vary or issues could arise.
*   **Accuracy:** In rare cases, half-precision can lead to minor numerical inaccuracies. If visual artifacts or unexpected behavior occur, disabling half-precision is a recommended troubleshooting step.

Sources:
*   [src/config/inference_config.py:38]()
*   [src/live_portrait_wrapper.py:70-76]()
*   [assets/docs/changelog/2024-07-10.md:21-23]()

## 2. `torch.compile` for Model Optimization

LivePortrait leverages `torch.compile` to optimize the underlying PyTorch models for faster inference. This feature, introduced in PyTorch 2.0, can provide significant speedups by compiling parts of the model into optimized kernels.

The `flag_do_torch_compile` parameter in `InferenceConfig` [src/config/inference_config.py:51]() controls whether this optimization is applied.

**Implementation:**
The `warping_module` and `spade_generator` are compiled using `torch.compile(model, mode='max-autotune')` during the initialization of `LivePortraitWrapper` [src/live_portrait_wrapper.py:63-66]() and `LivePortraitWrapperAnimal` [src/live_portrait_wrapper.py:379-382](). The `max-autotune` mode attempts to find the best possible compilation strategy for the given hardware.

**Usage:**
To enable `torch.compile` for the Gradio UI:

```bash
python app.py --flag_do_torch_compile
```

**Considerations:**
*   **First-time Overhead:** The first inference run with `torch.compile` enabled will incur an initial optimization process, which can take approximately one minute. Subsequent inferences will benefit from the compiled models.
*   **Performance Gains:** Speedups typically range from 20-30%, but can vary depending on the CUDA version and specific hardware configuration.
*   **Platform Support:** `torch.compile` is primarily supported on Linux systems with NVIDIA GPUs. It is explicitly noted as not supported on Windows and macOS [readme.md:252]().
*   **Error Suppression:** `torch._dynamo.config.suppress_errors = True` is used to ensure that if compilation fails for any reason, the system falls back to eager execution without crashing [src/live_portrait_wrapper.py:64]().

Sources:
*   [src/config/inference_config.py:51]()
*   [src/live_portrait_wrapper.py:63-66]()
*   [src/live_portrait_wrapper.py:379-382]()
*   [readme.md:252]()

## 3. Motion Templates

Motion templates (`.pkl` files) are a key optimization feature that also enhances privacy. Instead of processing the driving video repeatedly, its extracted motion information can be saved as a template.

**Benefits:**
*   **Accelerated Inference:** Once a motion template is generated from a driving video, it can be reused for subsequent animations, eliminating the need to re-extract motion features from the video each time. This significantly speeds up the animation process.
*   **Privacy Protection:** Motion templates contain only the motion data (keypoints, pose, expression) and do not store any visual information from the original driving video. This allows users to share or reuse motion without exposing the original driving subject's identity.

**Generation and Usage:**
Motion templates are automatically generated and saved as `.pkl` files with the same base name as the driving video (e.g., `d0.mp4` -> `d0.pkl`). These templates can then be used as input for the driving video argument (`-d` or `--driving`).

```bash
# Generate a motion template (happens automatically when using a video as driving input)
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d0.mp4

# Use a pre-generated motion template for animation
python inference.py -s assets/examples/source/s9.jpg -d assets/examples/driving/d5.pkl
```

Sources:
*   [readme.md:216-220]()
*   [assets/docs/changelog/2024-07-10.md:12-14]()

## 4. Hardware Considerations

The choice of hardware significantly impacts performance.

*   **NVIDIA GPUs:** Provide the best performance due to CUDA acceleration and support for half-precision inference and `torch.compile`.
*   **Apple Silicon (macOS):** Supported for human mode, but performance is considerably slower (e.g., 20x slower than an RTX 4090) [readme.md:158](). Animal mode is not supported on macOS due to `X-Pose` dependency limitations [readme.md:125]().
*   **CPU:** Supported as a fallback (`--flag_force_cpu`), but inference will be substantially slower.

Sources:
*   [readme.md:158]()
*   [readme.md:125]()

## 5. Inference Speed Evaluation

A dedicated script, `speed.py`, is provided to benchmark the inference speed of individual modules within the LivePortrait system. This script measures the average inference time for the Appearance Feature Extractor, Motion Extractor, Warping Network, SPADE Decoder, and the Stitching and Retargeting Modules.

**Execution:**

```bash
python speed.py
```

**Process:**
1.  **Initialization:** Random input tensors are generated and moved to the specified device (GPU by default) [speed.py:20-46]().
2.  **Model Loading and Compilation:** Models are loaded and compiled using `torch.compile` in `max-autotune` mode, and set to evaluation mode (`.eval()`) [speed.py:49-80]().
3.  **Warm-up:** Models are run for a few iterations to allow for JIT compilation and GPU warm-up before actual measurements begin [speed.py:83-97]().
4.  **Measurement:** Inference times are recorded for each module over 100 runs, with `torch.cuda.synchronize()` ensuring accurate timing [speed.py:100-143]().
5.  **Results:** Average and standard deviation of inference times (in milliseconds) are printed, along with the number of parameters for each model [speed.py:146-166]().

**Diagram: Inference Speed Evaluation Flow**
```mermaid
graph TD
    A[Start speed.py] --> B{Initialize Inputs<br/>(Random Tensors, GPU)}
    B --> C{Load Models<br/>(F, M, W, G, S, R)}
    C --> D{Compile Models<br/>(torch.compile, max-autotune)}
    D --> E{Warm-up Models<br/>(10 runs)}
    E --> F{Measure Inference Times<br/>(100 runs, cuda.synchronize)}
    F --> G{Calculate Averages & Std Dev}
    G --> H[Print Benchmark Results]
    H --> I[End]
```

Sources:
*   [speed.py]()
*   [speed.py:20-46]()
*   [speed.py:49-80]()
*   [speed.py:83-97]()
*   [speed.py:100-143]()
*   [speed.py:146-166]()

## 6. Other Optimizations

*   **Video Auto-Cropping:** The `--flag_crop_driving_video` option automatically crops driving videos to a 1:1 aspect ratio, focusing on the head area. This ensures consistent input dimensions for the models, which can contribute to more stable and efficient processing [readme.md:201-217]().
*   **Input Resizing:** Source images and videos are resized to a consistent `input_shape` (default 256x256) during preparation, ensuring uniform input to the neural networks [src/live_portrait_wrapper.py:88-90]().

Sources:
*   [readme.md:201-217]()
*   [src/live_portrait_wrapper.py:88-90]()

---

# Page: Changelog and Development History

# Changelog and Development History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/docs/LivePortrait-Gradio-2024-07-19.jpg](assets/docs/LivePortrait-Gradio-2024-07-19.jpg)
- [assets/docs/changelog/2024-07-10.md](assets/docs/changelog/2024-07-10.md)
- [assets/docs/changelog/2024-07-19.md](assets/docs/changelog/2024-07-19.md)
- [assets/docs/changelog/2024-07-24.md](assets/docs/changelog/2024-07-24.md)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)
- [assets/docs/changelog/2024-08-05.md](assets/docs/changelog/2024-08-05.md)
- [assets/docs/changelog/2024-08-06.md](assets/docs/changelog/2024-08-06.md)
- [assets/docs/changelog/2025-01-01.md](assets/docs/changelog/2025-01-01.md)
- [assets/docs/pose-edit-2024-07-24.jpg](assets/docs/pose-edit-2024-07-24.jpg)
- [assets/examples/driving/d20.mp4](assets/examples/driving/d20.mp4)
- [assets/examples/source/s22.jpg](assets/examples/source/s22.jpg)
- [assets/examples/source/s23.jpg](assets/examples/source/s23.jpg)

</details>



This document provides a chronological overview of the significant updates, new features, and improvements implemented in the LivePortrait project. It serves as a historical record of the project's evolution, highlighting key milestones and community contributions. For detailed information on specific functionalities, refer to the relevant wiki pages, such as [Core Animation Pipeline](#4) or [Configuration System](#5).

## 2024/08/06: Precise Portrait Editing

This update introduced a precise portrait editing feature within the Gradio interface. This functionality allows real-time adjustment of portrait parameters via sliders, with an option to reset all parameters.

Sources:
- [assets/docs/changelog/2024-08-06.md]()

## 2024/08/05: One-click Windows Installer

A one-click installer for Windows users was released, simplifying the setup process for both Human and Animal modes.

Sources:
- [assets/docs/changelog/2024-08-05.md]()

## 2024/08/02: Animals Mode and Driving Options

This release marked a major expansion with the introduction of an "Animals mode," enabling portrait animation for animal subjects. Alongside this, new driving options and a video retargeting feature were added for human portraits.

### Updates on Animals Mode

The Animals mode was fine-tuned on approximately 230K frames of various animals. Pre-trained weights are available for download.
To run the Animals mode, the X-Pose keypoint detector is required, which involves building a custom `MultiScaleDeformableAttention` operation.

**Running Animals Mode:**
*   **CLI:** Use `inference_animals.py` with `--no_flag_stitching` as stitching and retargeting modules are not trained for animal models.
*   **Gradio UI:** Launch `app_animals.py`.

**X-Pose Installation:**
The `MultiScaleDeformableAttention` OP needs to be built:
```bash
cd src/utils/dependencies/XPose/models/UniPose/ops
python setup.py build install
cd -
```

### Updates on Humans Mode

*   **Driving Options:** Introduced `expression-friendly` (default, reduces head wobbling) and `pose-friendly` options via `--driving_option`. A `--driving_multiplier` was added to adjust driving intensity.
*   **Video Retargeting in Gradio:** A feature to adjust the `target lip-open ratio` in source videos was implemented.

Sources:
- [assets/docs/changelog/2024-08-02.md]()

## 2024/07/24: Portrait Pose Editing and Detection Threshold

This update enhanced control over portrait pose and improved face detection capabilities.

### Updates

*   **Portrait Pose Editing:** Users can now adjust `relative pitch`, `relative yaw`, and `relative roll` directly within the Gradio interface.
*   **Detection Threshold:** A `--det_thresh` argument (default 0.15) was added to `inference.py` and `app.py` to increase recall for face detection, allowing more diverse subjects to be recognized.

Sources:
- [assets/docs/changelog/2024-07-24.md]()

## 2024/07/19: Portrait Video Editing (v2v)

A significant feature, Portrait Video Editing (also known as video-to-video or v2v), was implemented, allowing animation of source videos.

### Updates

*   **Portrait Video Editing (v2v):** This feature enables animating a source video. It requires the `pykalman` package. Key options include:
    *   `--source`: Specifies the source video.
    *   `--driving_smooth_observation_variance`: Adjusts temporal smoothness of motion.
    *   `--flag_video_editing_head_rotation`: Enables head pose motion transfer.
    *   `--flag_source_video_eye_retargeting`: Ensures eye-open scalar matches the first source frame.
*   **More Options in Gradio:** The Gradio interface was upgraded to include `Cropping Options for Source Image or Video` and `Cropping Options for Driving Video`.

Sources:
- [assets/docs/changelog/2024-07-19.md]()

## 2024/07/10: Audio/Video Concatenating, Auto-cropping, and Motion Templates

This update focused on improving video processing, user convenience, and privacy.

### Updates

*   **Audio and Video Concatenating:** If a driving video contains audio, it is now automatically included in the generated video. The output video also maintains the same FPS as the driving video. For Windows users, `ffprobe` and `ffmpeg` executables are required.
*   **Driving Video Auto-cropping:** Automatic cropping for driving videos was implemented, tracking facial landmarks to calculate a global 1:1 aspect ratio cropping box. This feature is enabled by `--flag_crop_driving_video`.
*   **Motion Template Making:** The ability to create motion templates (`.pkl` files) was added to protect privacy. These templates contain only motion data, making it impossible to reconstruct the original face. They can be generated and saved with the same name as the driving video (e.g., `d0.mp4` -> `d0.pkl`) and then used via `-d` or `--driving`.

### Others

*   **Black Box Problem:** A common issue where a black box appears in the output can be resolved by disabling half-precision inference using `--no_flag_use_half_precision`.

Sources:
- [assets/docs/changelog/2024-07-10.md]()

## 2025/01/01: Animals Model v1.1 Improvement

This update focused on enhancing the performance of the Animals model.

### Updates

*   **Animals Model v1.1:** The Animals model was improved with additional training data. While improvements for cats are subtle, dogs show better mouth recognition. The updated weights (v1.1) are available on HuggingFace and are enabled by default. Users can revert to the original version by modifying `version_animals` in [src/config/inference_config.py:26-29]().

Sources:
- [assets/docs/changelog/2025-01-01.md]()

## Development History Overview

The LivePortrait project has undergone continuous development, expanding its capabilities from human portrait animation to include animal subjects and advanced video editing features. The development has focused on improving user experience through Gradio UIs, enhancing control over animation parameters, and optimizing performance.

### Key Milestones

The following diagram illustrates the evolution of key features and their introduction over time.

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title LivePortrait Development Timeline

    section Core Features
    Initial Release                 : 2024-07-01, 2024-07-09
    Audio/Video Concatenating       : 2024-07-10, 2024-07-10
    Driving Video Auto-cropping     : 2024-07-10, 2024-07-10
    Motion Template Generation      : 2024-07-10, 2024-07-10
    Portrait Video Editing (v2v)    : 2024-07-19, 2024-07-19
    Portrait Pose Editing           : 2024-07-24, 2024-07-24
    Animals Mode Introduction       : 2024-08-02, 2024-08-02
    Driving Options (Human)         : 2024-08-02, 2024-08-02
    Video Retargeting (Human)       : 2024-08-02, 2024-08-02
    Windows One-click Installer     : 2024-08-05, 2024-08-05
    Precise Portrait Editing        : 2024-08-06, 2024-08-06
    Animals Model v1.1 Improvement  : 2025-01-01, 2025-01-01

    section User Interfaces
    CLI (Human)                     : 2024-07-01, 2024-07-09
    Gradio UI (Human)               : 2024-07-01, 2024-07-09
    Gradio UI Options Expansion     : 2024-07-19, 2024-07-19
    CLI (Animal)                    : 2024-08-02, 2024-08-02
    Gradio UI (Animal)              : 2024-08-02, 2024-08-02

    section Infrastructure & Dependencies
    FFmpeg/FFprobe Integration      : 2024-07-10, 2024-07-10
    X-Pose Integration              : 2024-08-02, 2024-08-02
```

Sources:
- [assets/docs/changelog/2024-08-06.md]()
- [assets/docs/changelog/2024-08-05.md]()
- [assets/docs/changelog/2024-08-02.md]()
- [assets/docs/changelog/2024-07-24.md]()
- [assets/docs/changelog/2024-07-19.md]()
- [assets/docs/changelog/2024-07-10.md]()
- [assets/docs/changelog/2025-01-01.md]()

---

# Page: Licensing and Legal Considerations

# Licensing and Legal Considerations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [assets/docs/changelog/2024-08-02.md](assets/docs/changelog/2024-08-02.md)

</details>



## Purpose and Scope

This page clarifies the licensing terms for the LivePortrait project and its dependencies. It addresses the legal implications of using LivePortrait for different purposes, particularly regarding commercial use. The information here is essential for understanding which components have licensing restrictions and what steps must be taken to ensure compliance.

For general information about the project, see [LivePortrait Project Overview](#1). For installation instructions, see [Installation and Setup](#1.1).

## LivePortrait Core License

The LivePortrait project itself is released under the **MIT License** [LICENSE:1-21](). This license permits:

- Commercial and private use
- Modification of the source code
- Distribution of the software
- Sublicensing

The MIT License imposes minimal restrictions, requiring only that the original copyright notice and license text be included in any distributed copies.

**Copyright holder:** Kuaishou Visual Generation and Interaction Center (2024)

Sources: [LICENSE]()

## Critical Licensing Restrictions: InsightFace

While the LivePortrait codebase is MIT-licensed, there is a significant licensing constraint related to **InsightFace**, which is used for face detection and landmark extraction in human portrait animation.

### InsightFace Licensing Terms

InsightFace code is released under the MIT License. However, **the pre-trained models of InsightFace are restricted to non-commercial research purposes only** [LICENSE:25-26]().

This means:

| Aspect | Details |
|--------|---------|
| **Code License** | MIT License (permissive) |
| **Model License** | Non-commercial research use only |
| **Commercial Use** | Requires replacement of InsightFace models |
| **Affected Components** | Face detection, landmark extraction in human mode |

### Commercial Use Compliance

If you intend to use LivePortrait for **commercial purposes**, you must [LICENSE:28-30]():

1. **Remove** the InsightFace detection models from your deployment
2. **Replace** them with alternative face detection models that are commercially licensed

This requirement applies specifically to the face detection and landmark extraction functionality used in human portrait animation (see [Cropper Module](#6.2)).

The LivePortrait codebase itself does not prevent this substitution—the `Cropper` class [src/utils/cropper.py]() is designed to work with different detection backends. However, the default pre-trained weights cannot be used commercially without licensing InsightFace separately.

Sources: [LICENSE]()

## X-Pose Licensing Restrictions (Animals Mode)

The animals mode of LivePortrait uses **X-Pose** for animal keypoint detection. X-Pose has explicit non-commercial restrictions.

### X-Pose Licensing Terms

X-Pose is restricted to **Non-commercial Scientific Research Purposes only** [assets/docs/changelog/2024-08-02.md:47]().

This restriction applies to:

- The X-Pose model weights
- The `MultiScaleDeformableAttention` operation used by X-Pose
- The `XPoseRunner` class [src/utils/animal_landmark_runner.py]()

### Commercial Use Compliance for Animals Mode

If you intend to use LivePortrait animals mode for **commercial purposes**, you must [assets/docs/changelog/2024-08-02.md:47]():

1. **Remove** the X-Pose model and detector
2. **Replace** it with an alternative animal keypoint detection system that permits commercial use

The `LivePortraitPipelineAnimal` and `LivePortraitWrapperAnimal` classes are designed to work with the X-Pose detector, but alternative implementations can be substituted if needed.

Sources: [assets/docs/changelog/2024-08-02.md:23-47]()

## Dependency Licensing Summary

The following table summarizes the licensing status of key dependencies:

| Dependency | License | Commercial Use | Notes |
|------------|---------|-----------------|-------|
| **LivePortrait (core)** | MIT | ✓ Permitted | Subject to InsightFace/X-Pose restrictions |
| **InsightFace (code)** | MIT | ✓ Permitted | Models restricted to research only |
| **InsightFace (models)** | Proprietary | ✗ Restricted | Must be replaced for commercial use |
| **X-Pose** | Proprietary | ✗ Restricted | Non-commercial research only |
| **PyTorch** | BSD | ✓ Permitted | Permissive open-source license |
| **ONNX Runtime** | MIT | ✓ Permitted | Permissive open-source license |
| **Gradio** | Apache 2.0 | ✓ Permitted | Permissive open-source license |
| **FFmpeg** | LGPL/GPL | ⚠ Conditional | Depends on build configuration |

Sources: [LICENSE](), [assets/docs/changelog/2024-08-02.md]()

## Licensing Decision Tree

The following diagram illustrates the licensing compliance path based on intended use:

```mermaid
graph TD
    A["Intended Use Case"] --> B{Commercial Use?}
    B -->|No - Research/Personal| C["✓ Use LivePortrait as-is<br/>with default models"]
    B -->|Yes - Commercial| D{Which Mode?}
    D -->|Human Mode| E["Replace InsightFace<br/>detection models"]
    D -->|Animals Mode| F["Replace X-Pose<br/>keypoint detector"]
    D -->|Both Modes| G["Replace both<br/>InsightFace and X-Pose"]
    E --> H["✓ Commercially compliant<br/>LivePortrait deployment"]
    F --> H
    G --> H
    C --> I["Review dependency<br/>licenses as needed"]
    I --> J["✓ Deployment ready"]
    H --> J
```

Sources: [LICENSE](), [assets/docs/changelog/2024-08-02.md]()

## Implementation Considerations for Commercial Deployment

### Replacing InsightFace (Human Mode)

The `Cropper` class [src/utils/cropper.py]() handles face detection and landmark extraction. To use an alternative detector:

1. Modify the `Cropper` initialization to load your alternative face detection model
2. Ensure the alternative detector outputs compatible landmark coordinates
3. Update the `crop_source_image`, `crop_source_video`, and `crop_driving_video` methods to use your detector
4. Verify that the output format matches the expected input for `LivePortraitPipeline` [src/live_portrait_pipeline.py]()

### Replacing X-Pose (Animals Mode)

The `XPoseRunner` class [src/utils/animal_landmark_runner.py]() encapsulates X-Pose functionality. To use an alternative animal keypoint detector:

1. Create a new runner class with the same interface as `XPoseRunner`
2. Implement keypoint detection using your alternative model
3. Update `LivePortraitPipelineAnimal` [src/live_portrait_pipeline_animal.py]() to use your new runner
4. Ensure output format compatibility with `LivePortraitWrapperAnimal` [src/live_portrait_wrapper_animal.py]()

Sources: [src/utils/cropper.py](), [src/utils/animal_landmark_runner.py](), [src/live_portrait_pipeline.py](), [src/live_portrait_pipeline_animal.py](), [src/live_portrait_wrapper_animal.py]()

## Third-Party Integrations and Licensing

Several third-party projects have integrated LivePortrait with alternative licensing approaches:

- **ComfyUI-LivePortraitKJ** includes MediaPipe as an alternative to InsightFace, maintaining MIT and Apache 2.0 licensing [assets/docs/changelog/2024-08-02.md:58]()
- **ComfyUI-AdvancedLivePortrait** provides additional features while maintaining compatibility with the core system [assets/docs/changelog/2024-08-02.md:59]()

These integrations demonstrate that substituting detection backends is feasible and can be done while maintaining overall system functionality.

Sources: [assets/docs/changelog/2024-08-02.md:57-59]()

## Disclaimer

This page provides general information about licensing terms. It is not legal advice. For definitive guidance on licensing compliance, particularly for commercial deployments, consult with a legal professional familiar with software licensing and the specific jurisdictions in which you operate.

The licensing information reflects the state of the project as documented in the repository. Always verify current licensing terms by reviewing:

- [LICENSE]() file in the repository root
- Official documentation for InsightFace and X-Pose projects
- License files included with dependency packages

Sources: [LICENSE]()