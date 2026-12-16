# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document introduces the Ditto talking head synthesis system, a motion-space diffusion model for controllable realtime talking head synthesis. The system generates realistic talking head videos from audio input and a source image, using advanced neural networks and diffusion models to create natural-looking facial expressions and lip synchronization.

For detailed setup instructions, see [Getting Started](#2). For technical details about the system architecture, see [System Architecture](#3). For information about individual processing components, see [Core Components](#4).

## Purpose and Capabilities

Ditto is designed to generate high-quality talking head videos in real-time by:

- Converting audio speech into corresponding facial motions and expressions
- Preserving the identity and appearance of the source person
- Generating temporally coherent video sequences
- Supporting multiple deployment formats for different performance requirements

The system operates on the principle of motion-space diffusion, where facial motion is generated in a latent space and then applied to the source image to create the final video frames.

**Key Features:**
- Real-time inference capability
- Support for arbitrary source images
- High-quality facial animation with natural expressions
- Multi-format model deployment (PyTorch, ONNX, TensorRT)
- Robust face detection and landmark tracking

Sources: [README.md:1-41]()

## System Architecture

The Ditto system follows a modular pipeline architecture that processes audio and image inputs through several specialized neural networks to generate talking head videos.

### Main Processing Pipeline

```mermaid
graph TB
    subgraph "Entry Points"
        inference["inference.py<br/>Main orchestrator"]
        cvt["cvt_onnx_to_trt.py<br/>Model conversion"]
    end
    
    subgraph "Core Processing Components"
        AvatarRegistrar["AvatarRegistrar<br/>Source image processing"]
        Audio2Motion["Audio2Motion<br/>Motion generation from audio"]
        WarpNetwork["WarpNetwork<br/>Feature warping"]
        StitchNetwork["StitchNetwork<br/>Final composition"]
    end
    
    subgraph "Neural Network Models"
        LMDM["LMDM<br/>Latent Motion Diffusion Model"]
        AppearanceExtractor["AppearanceExtractor<br/>Visual feature extraction"]
        MotionExtractor["MotionExtractor<br/>Motion feature extraction"]
        Decoder["Decoder<br/>Image generation"]
    end
    
    subgraph "Auxiliary Models"
        HuBERT["HuBERT<br/>Audio feature extraction"]
        RetinaFace["RetinaFace<br/>Face detection"]
        Landmark106["Landmark106<br/>106-point landmarks"]
        Landmark203["Landmark203<br/>203-point landmarks"]
    end
    
    inference --> AvatarRegistrar
    inference --> Audio2Motion
    inference --> WarpNetwork
    inference --> StitchNetwork
    
    AvatarRegistrar --> AppearanceExtractor
    AvatarRegistrar --> RetinaFace
    AvatarRegistrar --> Landmark106
    AvatarRegistrar --> Landmark203
    
    Audio2Motion --> HuBERT
    Audio2Motion --> LMDM
    
    WarpNetwork --> MotionExtractor
    StitchNetwork --> Decoder
    
    cvt --> inference
```

Sources: [README.md:136-168]()

### Model Format Support

The system supports three model formats for different deployment scenarios:

```mermaid
graph LR
    subgraph "Development Format"
        PyTorch["PyTorch Models<br/>./checkpoints/ditto_pytorch/models/<br/>appearance_extractor.pth<br/>decoder.pth<br/>lmdm_v0.4_hubert.pth<br/>motion_extractor.pth<br/>stitch_network.pth<br/>warp_network.pth"]
    end
    
    subgraph "Universal Format"
        ONNX["ONNX Models<br/>./checkpoints/ditto_onnx/<br/>appearance_extractor.onnx<br/>decoder.onnx<br/>lmdm_v0.4_hubert.onnx<br/>motion_extractor.onnx<br/>stitch_network.onnx<br/>warp_network.onnx"]
    end
    
    subgraph "Production Format"
        TensorRT["TensorRT Engines<br/>./checkpoints/ditto_trt_Ampere_Plus/<br/>appearance_extractor_fp16.engine<br/>decoder_fp16.engine<br/>lmdm_v0.4_hubert_fp32.engine<br/>motion_extractor_fp32.engine<br/>stitch_network_fp16.engine<br/>warp_network_fp16.engine"]
    end
    
    subgraph "Configuration Files"
        cfg_pytorch["v0.4_hubert_cfg_pytorch.pkl"]
        cfg_trt["v0.4_hubert_cfg_trt.pkl"]
        cfg_trt_online["v0.4_hubert_cfg_trt_online.pkl"]
    end
    
    PyTorch --> cfg_pytorch
    ONNX --> TensorRT
    TensorRT --> cfg_trt
    TensorRT --> cfg_trt_online
```

Sources: [README.md:89-198]()

## Core Components

The system consists of several key processing components that work together to generate talking head videos:

### Primary Processing Flow

| Component | Function | Input | Output |
|-----------|----------|--------|--------|
| `AvatarRegistrar` | Processes source image to extract facial features | Source image | Face landmarks, appearance features |
| `Audio2Motion` | Converts audio to motion parameters | Audio file | Motion sequences |
| `WarpNetwork` | Applies motion to appearance features | Appearance + motion | Warped features |
| `StitchNetwork` | Composites final video frames | Warped features | Output video frames |

### Neural Network Models

The core neural networks include:

- **`LMDM` (Latent Motion Diffusion Model)**: Generates realistic facial motion from audio features using diffusion processes
- **`AppearanceExtractor`**: Extracts visual appearance features from the source image
- **`MotionExtractor`**: Processes motion information for facial animation
- **`Decoder`**: Generates final image frames from processed features

### Auxiliary Models

Supporting models handle preprocessing tasks:

- **`HuBERT`**: Extracts audio features for motion generation
- **`RetinaFace`**: Detects faces in source images
- **`Landmark106`/`Landmark203`**: Provide different levels of facial landmark detection

Sources: [README.md:104-129]()

## Input and Output Flow

The system processes inputs through a defined pipeline:

```mermaid
flowchart TD
    subgraph "Inputs"
        audio["Audio File<br/>./example/audio.wav"]
        source["Source Image<br/>./example/image.png"]
    end
    
    subgraph "Configuration"
        cfg["Configuration<br/>./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl"]
    end
    
    subgraph "Processing Pipeline"
        inference_py["inference.py<br/>--data_root<br/>--cfg_pkl<br/>--audio_path<br/>--source_path<br/>--output_path"]
    end
    
    subgraph "Output"
        video["Generated Video<br/>./tmp/result.mp4"]
    end
    
    audio --> inference_py
    source --> inference_py
    cfg --> inference_py
    inference_py --> video
```

### Command Line Interface

The main entry point is `inference.py`, which accepts the following parameters:

- `--data_root`: Path to model files directory
- `--cfg_pkl`: Path to configuration pickle file
- `--audio_path`: Input audio file path
- `--source_path`: Source image file path
- `--output_path`: Output video file path

Example usage:
```bash
python inference.py \
    --data_root "./checkpoints/ditto_trt_Ampere_Plus" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

Sources: [README.md:138-158]()

## Technical Foundation

Ditto is built on motion-space diffusion, a novel approach that generates facial animations by:

1. **Audio Feature Extraction**: Converting speech audio into semantic features using HuBERT
2. **Motion Generation**: Using the LMDM diffusion model to generate facial motion parameters
3. **Appearance Preservation**: Maintaining the source person's identity through appearance feature extraction
4. **Temporal Consistency**: Ensuring smooth animation across video frames
5. **Real-time Performance**: Optimized for real-time inference through TensorRT acceleration

The system achieves controllable synthesis by operating in motion space rather than directly generating pixel values, allowing for more stable and realistic facial animations.

Sources: [README.md:1-1]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides instructions for setting up and running the Ditto talking head synthesis system. It covers environment setup, model installation, and basic inference operations. For a conceptual overview of the system, see [Overview](#1). For technical details about model conversion, see [Model Conversion](#2.1).

## System Requirements

Before setting up Ditto, ensure your system meets the following requirements:

| Component | Requirement |
|-----------|-------------|
| OS | Tested on CentOS 7.2 (Linux-based OS recommended) |
| GPU | NVIDIA GPU with CUDA support (tested on A100) |
| Python | 3.10 |
| TensorRT | 8.6.1 |
| Others | ffmpeg (if not using conda) |

Sources: [README.md:44-49]()

## Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/antgroup/ditto-talkinghead
cd ditto-talkinghead
```

### Step 2: Set Up the Environment

You can set up the environment using either Conda or Pip.

#### Option A: Conda (Recommended)

```bash
conda env create -f environment.yaml
conda activate ditto
```

#### Option B: Pip

If you have issues with Conda, you can use pip after installing PyTorch, CUDA, and cuDNN:

```bash
pip install \
    tensorrt==8.6.1 \
    librosa \
    tqdm \
    filetype \
    imageio \
    opencv_python_headless \
    scikit-image \
    cython \
    cuda-python \
    imageio-ffmpeg \
    colored \
    polygraphy \
    numpy==2.0.1
```

If you don't use Conda, you'll need to install ffmpeg separately according to the [official website](https://www.ffmpeg.org/download.html).

Sources: [README.md:51-84](), [environment.yaml:1-142]()

## Downloading Model Checkpoints

To download the necessary model files:

```bash
git lfs install
git clone https://huggingface.co/digital-avatar/ditto-talkinghead checkpoints
```

This will create a `checkpoints` directory with the following structure:

```
./checkpoints/
├── ditto_cfg
│   ├── v0.4_hubert_cfg_pytorch.pkl     # PyTorch config
│   ├── v0.4_hubert_cfg_trt.pkl         # TensorRT offline config
│   └── v0.4_hubert_cfg_trt_online.pkl  # TensorRT online config
├── ditto_onnx
│   ├── appearance_extractor.onnx
│   ├── blaze_face.onnx
│   ├── decoder.onnx
│   ├── hubert.onnx
│   ├── lmdm_v0.4_hubert.onnx
│   ├── motion_extractor.onnx
│   ├── stitch_network.onnx
│   ├── warp_network.onnx
│   └── ...
├── ditto_pytorch
│   ├── aux_models
│   │   ├── 2d106det.onnx
│   │   ├── det_10g.onnx
│   │   ├── face_landmarker.task
│   │   ├── hubert_streaming_fix_kv.onnx
│   │   └── landmark203.onnx
│   └── models
│       ├── appearance_extractor.pth
│       ├── decoder.pth
│       ├── lmdm_v0.4_hubert.pth
│       ├── motion_extractor.pth
│       ├── stitch_network.pth
│       └── warp_network.pth
└── ditto_trt_Ampere_Plus
    ├── appearance_extractor_fp16.engine
    ├── blaze_face_fp16.engine
    ├── decoder_fp16.engine
    ├── hubert_fp32.engine
    ├── lmdm_v0.4_hubert_fp32.engine
    ├── motion_extractor_fp32.engine
    ├── stitch_network_fp16.engine
    ├── warp_network_fp16.engine
    └── ...
```

### Core Model Components

The downloaded models correspond to the main processing components:

```mermaid
flowchart LR
    subgraph "Core Neural Networks"
        AppearanceExtractor["appearance_extractor\n(AppearanceFeatureExtractor)"]
        MotionExtractor["motion_extractor\n(MotionExtractor)"]
        LMDM["lmdm_v0.4_hubert\n(LatentMotionDiffusionModel)"]
        WarpNetwork["warp_network\n(WarpingNetwork)"]
        Decoder["decoder\n(SPADEDecoder)"]
        StitchNetwork["stitch_network\n(StitchingNetwork)"]
    end
    
    subgraph "Auxiliary Models"
        HuBERT["hubert\n(HubertStreamingONNX)"]
        BlazeFace["blaze_face\n(BlazeFace)"]
        Landmark106["landmark106\n(Landmark106)"]
        Landmark203["landmark203\n(Landmark203)"]
    end
    
    AppearanceExtractor --> WarpNetwork
    MotionExtractor --> LMDM
    HuBERT --> LMDM
    LMDM --> WarpNetwork
    WarpNetwork --> Decoder
    Decoder --> StitchNetwork
```

Sources: [README.md:87-132]()

## Model Formats and Conversion

The Ditto system supports three model formats for different use cases:

| Format | Use Case | Performance | Compatibility |
|--------|----------|-------------|---------------|
| PyTorch | Development, debugging | Moderate | High |
| ONNX | Cross-platform deployment | Good | High |
| TensorRT | Production, GPU optimization | Best | GPU-specific |

### Model Format Selection

Choose the appropriate model format based on your needs:

```mermaid
flowchart TD
    Start["Select Model Format"]
    
    Development{"Development or\nDebugging?"}
    GPUOptimization{"Need GPU\nOptimization?"}
    CompatibleGPU{"Compatible with\nAmpere+ GPU?"}
    
    Start --> Development
    Development -->|"Yes"| PyTorch["PyTorch Models\n(.pth files)"]
    Development -->|"No"| GPUOptimization
    GPUOptimization -->|"Yes"| CompatibleGPU
    GPUOptimization -->|"No"| ONNX["ONNX Models\n(.onnx files)"]
    CompatibleGPU -->|"Yes"| PreBuiltTRT["Pre-built TensorRT\n(ditto_trt_Ampere_Plus)"]
    CompatibleGPU -->|"No"| CustomTRT["Custom TensorRT\n(convert from ONNX)"]
    
    CustomTRT -.->|"See Model Conversion"| Conversion["Model Conversion Guide"]
```

For detailed model conversion instructions, see [Model Conversion](#2.1).

Sources: [README.md:171-209]()

## Running Inference

After setting up the environment and models, you can run inference using the `inference.py` script.

### Basic Command Structure

The `inference.py` script orchestrates the entire talking head synthesis pipeline:

```mermaid
flowchart TD
    subgraph "Input Parameters"
        AudioPath["--audio_path\n(.wav file)"]
        SourcePath["--source_path\n(.png file)"]
        DataRoot["--data_root\n(Model directory)"]
        CfgPkl["--cfg_pkl\n(Configuration .pkl)"]
        OutputPath["--output_path\n(.mp4 file)"]
    end
    
    subgraph "inference.py Processing"
        ParseCfg["parse_cfg()\nLoad configuration"]
        InitRegistrar["AvatarRegistrar()\nProcess source image"]
        InitA2M["Audio2Motion()\nProcess audio input"]
        RunInference["run_inference()\nGenerate video frames"]
    end
    
    subgraph "Core Components"
        AppearanceExtractor["AppearanceFeatureExtractor"]
        MotionExtractor["MotionExtractor"]
        LMDM["LatentMotionDiffusionModel"]
        WarpNetwork["WarpingNetwork"]
        Decoder["SPADEDecoder"]
        StitchNetwork["StitchingNetwork"]
    end
    
    AudioPath --> ParseCfg
    SourcePath --> ParseCfg
    DataRoot --> ParseCfg
    CfgPkl --> ParseCfg
    
    ParseCfg --> InitRegistrar
    ParseCfg --> InitA2M
    InitRegistrar --> RunInference
    InitA2M --> RunInference
    
    RunInference --> AppearanceExtractor
    RunInference --> MotionExtractor
    RunInference --> LMDM
    RunInference --> WarpNetwork
    RunInference --> Decoder
    RunInference --> StitchNetwork
    
    RunInference --> OutputPath
```

### Example Commands

#### TensorRT Models (Best Performance)

```bash
python inference.py \
    --data_root "./checkpoints/ditto_trt_Ampere_Plus" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

#### PyTorch Models (Development/Debugging)

```bash
python inference.py \
    --data_root "./checkpoints/ditto_pytorch" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_pytorch.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

#### Custom TensorRT Models (Converted for Your GPU)

```bash
python inference.py \
    --data_root "./checkpoints/ditto_trt_custom" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

### Command Parameters

| Parameter | Description | PyTorch Example | TensorRT Example |
|-----------|-------------|-----------------|------------------|
| `--data_root` | Directory containing model files | `"./checkpoints/ditto_pytorch"` | `"./checkpoints/ditto_trt_Ampere_Plus"` |
| `--cfg_pkl` | Path to configuration file | `"./checkpoints/ditto_cfg/v0.4_hubert_cfg_pytorch.pkl"` | `"./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl"` |
| `--audio_path` | Path to input audio file | `"./example/audio.wav"` | `"./example/audio.wav"` |
| `--source_path` | Path to input image file | `"./example/image.png"` | `"./example/image.png"` |
| `--output_path` | Path to save output video | `"./tmp/result.mp4"` | `"./tmp/result.mp4"` |

### Model Format Selection Guide

```mermaid
flowchart TD
    Start["Choose Model Format"]
    
    Purpose{"Primary Use Case"}
    GPUCheck{"GPU Compatibility"}
    PerformanceNeeds{"Performance Requirements"}
    
    Start --> Purpose
    
    Purpose -->|"Development/Research"| PyTorch["Use PyTorch Models\n--data_root ditto_pytorch\n--cfg_pkl v0.4_hubert_cfg_pytorch.pkl"]
    Purpose -->|"Production"| GPUCheck
    
    GPUCheck -->|"Ampere+ GPU"| PreBuiltTRT["Use Pre-built TensorRT\n--data_root ditto_trt_Ampere_Plus\n--cfg_pkl v0.4_hubert_cfg_trt.pkl"]
    GPUCheck -->|"Older GPU"| PerformanceNeeds
    
    PerformanceNeeds -->|"High Performance"| CustomTRT["Convert to Custom TensorRT\n--data_root ditto_trt_custom\n--cfg_pkl v0.4_hubert_cfg_trt.pkl"]
    PerformanceNeeds -->|"Standard Performance"| ONNX["Use ONNX Models\n(requires custom integration)"]
```

Sources: [README.md:134-209](), [inference.py:1-200]()

## Next Steps

After successfully running inference:
- For details on model conversion, see [Model Conversion](#2.1)
- For information on system architecture, see [System Architecture](#3)
- For details on core components, see [Core Components](#4)

---

# Page: Model Conversion

# Model Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [scripts/cvt_onnx_to_trt.py](scripts/cvt_onnx_to_trt.py)

</details>



This document covers the process of converting ONNX models to TensorRT engines for optimal GPU performance in the Ditto talking head synthesis system. The conversion process is essential when the pre-built TensorRT engines are not compatible with your GPU hardware.

For information about the different model formats supported by the system, see [Model Formats](#3.2). For details on the overall system architecture, see [System Architecture](#3).

## Purpose and Scope

The model conversion process transforms universal ONNX models into hardware-optimized TensorRT engines. This conversion is required when:

- Your GPU does not support the pre-built `Ampere_Plus` TensorRT engines
- You need to create TensorRT engines for custom hardware configurations
- You want to optimize models for specific GPU architectures

The conversion process handles multiple neural network models with different precision requirements and optimization settings.

## Conversion Pipeline Overview

The conversion pipeline transforms ONNX models into TensorRT engines through a automated process that handles hardware compatibility, precision selection, and model-specific optimizations.

```mermaid
flowchart TD
    subgraph "Input Models"
        ONNX_DIR["checkpoints/ditto_onnx/"]
        ONNX_FILES["ONNX Model Files<br/>(.onnx)"]
        PLUGIN["libgrid_sample_3d_plugin.so"]
    end
    
    subgraph "Conversion Process"
        SCRIPT["cvt_onnx_to_trt.py"]
        GPU_CHECK["GPU Capability Detection"]
        PRECISION_SELECT["Precision Selection<br/>(FP16/FP32)"]
        POLYGRAPHY["Polygraphy Conversion"]
        CUSTOM_CONV["Custom Grid Sample<br/>Conversion"]
    end
    
    subgraph "Output Models"
        TRT_DIR["checkpoints/ditto_trt_custom/"]
        TRT_FILES["TensorRT Engine Files<br/>(.engine)"]
    end
    
    ONNX_DIR --> ONNX_FILES
    ONNX_FILES --> SCRIPT
    PLUGIN --> SCRIPT
    
    SCRIPT --> GPU_CHECK
    GPU_CHECK --> PRECISION_SELECT
    PRECISION_SELECT --> POLYGRAPHY
    PRECISION_SELECT --> CUSTOM_CONV
    
    POLYGRAPHY --> TRT_FILES
    CUSTOM_CONV --> TRT_FILES
    TRT_FILES --> TRT_DIR
```

**Sources:** [scripts/cvt_onnx_to_trt.py:1-164](), [README.md:162-168]()

## Hardware Compatibility Detection

The conversion process automatically detects GPU capabilities and applies appropriate hardware compatibility settings. The system supports two main compatibility modes based on GPU compute capability.

```mermaid
flowchart TD
    subgraph "GPU Detection"
        GPU_CAP["torch.cuda.get_device_capability()"]
        CAP_CHECK{"Compute Capability >= 8.0?"}
    end
    
    subgraph "Compatibility Settings"
        AMPERE_PLUS["Ampere_Plus Compatible<br/>--hardware-compatibility-level=Ampere_Plus"]
        NO_COMPAT["No Hardware Compatibility<br/>Standard Build"]
    end
    
    subgraph "TensorRT Configuration"
        TRT_CONFIG["TensorRT Builder Config"]
        HW_COMPAT["HardwareCompatibilityLevel.AMPERE_PLUS"]
        STANDARD["Standard Configuration"]
    end
    
    GPU_CAP --> CAP_CHECK
    CAP_CHECK -->|Yes| AMPERE_PLUS
    CAP_CHECK -->|No| NO_COMPAT
    
    AMPERE_PLUS --> HW_COMPAT
    NO_COMPAT --> STANDARD
    
    HW_COMPAT --> TRT_CONFIG
    STANDARD --> TRT_CONFIG
```

**Sources:** [scripts/cvt_onnx_to_trt.py:7-11](), [scripts/cvt_onnx_to_trt.py:63-72]()

## Model-Specific Conversion Requirements

Different models in the system require different precision levels and optimization settings. The conversion process applies model-specific configurations based on the model name and type.

| Model Name | Precision | Special Requirements | Conversion Method |
|------------|-----------|---------------------|-------------------|
| `appearance_extractor` | FP16 | Standard optimization | `polygraphy` |
| `motion_extractor` | FP32 | Higher precision required | `polygraphy` |
| `hubert` | FP32 | Audio processing precision | `polygraphy` with shapes |
| `wavlm` | FP32 | Audio processing precision | `polygraphy` with shapes |
| `lmdm_*` | FP32 | Diffusion model precision | `polygraphy` |
| `warp_network` | FP16 | Grid sample plugin required | Custom TensorRT API |
| `decoder` | FP16 | Standard optimization | `polygraphy` |
| `stitch_network` | FP16 | Standard optimization | `polygraphy` |

**Sources:** [scripts/cvt_onnx_to_trt.py:116](), [scripts/cvt_onnx_to_trt.py:140-143]()

## Precision and Optimization Settings

The conversion process applies different precision and optimization settings based on model requirements and hardware capabilities.

```mermaid
flowchart TD
    subgraph "Model Classification"
        MODEL_NAME["Model Name"]
        PRECISION_CHECK{"motion_extractor, hubert,<br/>wavlm, or lmdm_*?"}
    end
    
    subgraph "Precision Selection"
        FP32_MODELS["FP32 Precision<br/>Higher accuracy"]
        FP16_MODELS["FP16 Precision<br/>Performance optimized"]
    end
    
    subgraph "Optimization Settings"
        BUILDER_OPT["Builder Optimization Level 5"]
        PROFILE_SHARING["Profile Sharing Feature"]
        LAYER_PRECISION["Layer-specific Precision<br/>(GridSample → FP32)"]
    end
    
    MODEL_NAME --> PRECISION_CHECK
    PRECISION_CHECK -->|Yes| FP32_MODELS
    PRECISION_CHECK -->|No| FP16_MODELS
    
    FP32_MODELS --> BUILDER_OPT
    FP16_MODELS --> BUILDER_OPT
    
    BUILDER_OPT --> PROFILE_SHARING
    PROFILE_SHARING --> LAYER_PRECISION
```

**Sources:** [scripts/cvt_onnx_to_trt.py:116](), [scripts/cvt_onnx_to_trt.py:20](), [scripts/cvt_onnx_to_trt.py:77](), [scripts/cvt_onnx_to_trt.py:94-100]()

## Grid Sample Plugin Handling

The `warp_network` model requires special handling due to its use of 3D grid sampling operations. This model uses a custom TensorRT plugin and requires a different conversion approach.

```mermaid
flowchart TD
    subgraph "Plugin Loading"
        PLUGIN_FILE["libgrid_sample_3d_plugin.so"]
        TRT_INIT["trt.init_libnvinfer_plugins()"]
        PLUGIN_REGISTRY["builder.get_plugin_registry()"]
    end
    
    subgraph "Network Configuration"
        ONNX_PARSER["TensorRT ONNX Parser"]
        NETWORK_BUILD["Network Definition"]
        LAYER_ITERATION["Layer Precision Override"]
    end
    
    subgraph "Special Handling"
        GRIDSAMPLE_DETECT{"Layer contains 'GridSample'?"}
        FORCE_FP32["Force FP32 Precision"]
        STANDARD_LAYER["Standard Layer Precision"]
    end
    
    PLUGIN_FILE --> TRT_INIT
    TRT_INIT --> PLUGIN_REGISTRY
    PLUGIN_REGISTRY --> ONNX_PARSER
    
    ONNX_PARSER --> NETWORK_BUILD
    NETWORK_BUILD --> LAYER_ITERATION
    LAYER_ITERATION --> GRIDSAMPLE_DETECT
    
    GRIDSAMPLE_DETECT -->|Yes| FORCE_FP32
    GRIDSAMPLE_DETECT -->|No| STANDARD_LAYER
```

**Sources:** [scripts/cvt_onnx_to_trt.py:28-106](), [scripts/cvt_onnx_to_trt.py:94-100]()

## Input Shape Optimization

Certain models require specific input shape configurations for optimal performance. The conversion process applies model-specific shape optimizations.

| Model | Input Parameter | Min Shape | Max Shape | Optimal Shape |
|-------|----------------|-----------|-----------|---------------|
| `wavlm` | `audio` | `[1,1000]` | `[1,320080]` | `[1,320080]` |
| `hubert` | `input_values` | `[1,3240]` | `[1,12960]` | `[1,6480]` |

**Sources:** [scripts/cvt_onnx_to_trt.py:119-130]()

## Conversion Workflow

The main conversion workflow is orchestrated by the `main()` function which processes all ONNX models in the source directory.

```mermaid
flowchart TD
    subgraph "Initialization"
        ARGS["Command Line Arguments"]
        DIR_CHECK["Directory Validation"]
        PLUGIN_PATH["Plugin Path Resolution"]
    end
    
    subgraph "Model Processing"
        LIST_MODELS["List ONNX Models"]
        MODEL_LOOP["For Each Model"]
        SKIP_CHECK{"Engine Exists?"}
        PRECISION_SELECT["Select Precision"]
        CONVERSION_TYPE{"warp_network?"}
    end
    
    subgraph "Conversion Methods"
        CUSTOM_CONV["onnx_to_trt_for_gridsample()"]
        STANDARD_CONV["onnx_to_trt()"]
    end
    
    ARGS --> DIR_CHECK
    DIR_CHECK --> PLUGIN_PATH
    PLUGIN_PATH --> LIST_MODELS
    
    LIST_MODELS --> MODEL_LOOP
    MODEL_LOOP --> SKIP_CHECK
    SKIP_CHECK -->|No| PRECISION_SELECT
    SKIP_CHECK -->|Yes| MODEL_LOOP
    
    PRECISION_SELECT --> CONVERSION_TYPE
    CONVERSION_TYPE -->|Yes| CUSTOM_CONV
    CONVERSION_TYPE -->|No| STANDARD_CONV
    
    CUSTOM_CONV --> MODEL_LOOP
    STANDARD_CONV --> MODEL_LOOP
```

**Sources:** [scripts/cvt_onnx_to_trt.py:108-146](), [scripts/cvt_onnx_to_trt.py:149-163]()

## Usage Example

The conversion script is invoked from the command line with source and destination directories:

```bash
python scripts/cvt_onnx_to_trt.py \
    --onnx_dir "./checkpoints/ditto_onnx" \
    --trt_dir "./checkpoints/ditto_trt_custom"
```

This command converts all ONNX models in the source directory to TensorRT engines in the destination directory, applying appropriate optimizations and precision settings for each model.

**Sources:** [README.md:164-166](), [scripts/cvt_onnx_to_trt.py:151-154]()

## Output Structure

After conversion, the TensorRT directory contains optimized engine files with precision suffixes:

```
checkpoints/ditto_trt_custom/
├── appearance_extractor_fp16.engine
├── motion_extractor_fp32.engine
├── hubert_fp32.engine
├── lmdm_v0.4_hubert_fp32.engine
├── warp_network_fp16.engine
├── decoder_fp16.engine
└── stitch_network_fp16.engine
```

The naming convention follows the pattern: `{model_name}_fp{precision}.engine` where precision is either 16 or 32.

**Sources:** [scripts/cvt_onnx_to_trt.py:134](), [README.md:117-129]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [core/models/modules/__init__.py](core/models/modules/__init__.py)

</details>



This document provides a high-level overview of the Ditto talking head synthesis system architecture, focusing on the multi-format model support, core processing pipeline, and component interactions. The system implements a motion-space diffusion model for controllable realtime talking head synthesis with support for PyTorch, ONNX, and TensorRT model formats.

For detailed information about individual components, see [Core Components](#4). For configuration specifics, see [Configuration System](#3.1). For model format details, see [Model Formats](#3.2).

## Overall System Architecture

The Ditto system follows a modular architecture with clear separation between input processing, core inference pipeline, and output generation. The system is designed to support multiple deployment scenarios through different model formats.

### System Overview

```mermaid
graph TB
    subgraph "Entry Points"
        inference["inference.py"]
        cvt_script["cvt_onnx_to_trt.py"]
    end
    
    subgraph "Input Processing"
        audio_input["Audio Input (.wav)"]
        image_input["Source Image (.png)"]
        cfg_files["Configuration Files (.pkl)"]
    end
    
    subgraph "Core Pipeline Components"
        avatar_reg["AvatarRegistrar"]
        audio2motion["Audio2Motion"]
        core_models["Core Model Components"]
    end
    
    subgraph "Model Backends"
        pytorch_models["PyTorch Models (.pth)"]
        onnx_models["ONNX Models (.onnx)"]
        trt_engines["TensorRT Engines (.engine)"]
    end
    
    subgraph "Output"
        video_output["Generated Video (.mp4)"]
    end
    
    audio_input --> inference
    image_input --> inference
    cfg_files --> inference
    
    inference --> avatar_reg
    inference --> audio2motion
    avatar_reg --> core_models
    audio2motion --> core_models
    
    core_models --> pytorch_models
    core_models --> onnx_models
    core_models --> trt_engines
    
    onnx_models --> cvt_script
    cvt_script --> trt_engines
    
    core_models --> video_output
```

Sources: [README.md:136-168](), [README.md:200-209](), [README.md:164-166]()

## Multi-Format Model Support

The system supports three model formats, each optimized for different use cases:

| Format | Use Case | Configuration | Location |
|--------|----------|---------------|----------|
| PyTorch | Development, Research | `v0.4_hubert_cfg_pytorch.pkl` | `checkpoints/ditto_pytorch/` |
| ONNX | Cross-platform compatibility | Embedded metadata | `checkpoints/ditto_onnx/` |
| TensorRT | Production deployment | `v0.4_hubert_cfg_trt.pkl` | `checkpoints/ditto_trt_Ampere_Plus/` |

### Model Format Architecture

```mermaid
graph TB
    subgraph "Development Format"
        pytorch_cfg["v0.4_hubert_cfg_pytorch.pkl"]
        pytorch_models["PyTorch Models"]
        pytorch_aux["aux_models/"]
        pytorch_main["models/"]
    end
    
    subgraph "Universal Format"
        onnx_models["ONNX Models"]
        onnx_plugin["libgrid_sample_3d_plugin.so"]
    end
    
    subgraph "Production Format"
        trt_cfg_offline["v0.4_hubert_cfg_trt.pkl"]
        trt_cfg_online["v0.4_hubert_cfg_trt_online.pkl"]
        trt_engines["TensorRT Engines"]
    end
    
    pytorch_cfg -.-> pytorch_models
    pytorch_models --> pytorch_aux
    pytorch_models --> pytorch_main
    
    pytorch_models --> onnx_models
    onnx_models --> onnx_plugin
    
    onnx_models --> trt_engines
    trt_cfg_offline -.-> trt_engines
    trt_cfg_online -.-> trt_engines
    
    cvt_script["cvt_onnx_to_trt.py"]
    onnx_models --> cvt_script
    cvt_script --> trt_engines
```

Sources: [README.md:97-130](), [README.md:177-198](), [README.md:164-166]()

## Core Processing Pipeline

The system's core processing pipeline consists of six main neural network components that work together to generate talking head videos from audio and source images.

### Core Model Components

```mermaid
graph TB
    subgraph "Feature Extraction"
        appearance_extractor["AppearanceFeatureExtractor"]
        motion_extractor["MotionExtractor"]
    end
    
    subgraph "Motion Generation"
        lmdm["LMDM"]
    end
    
    subgraph "Image Synthesis"
        warping_network["WarpingNetwork"]
        spade_decoder["SPADEDecoder"]
        stitching_network["StitchingNetwork"]
    end
    
    subgraph "Auxiliary Models"
        hubert["hubert.onnx"]
        landmark_models["landmark106.onnx, landmark203.onnx"]
        face_detection["blaze_face.onnx, insightface_det.onnx"]
        face_mesh["face_mesh.onnx"]
    end
    
    appearance_extractor --> warping_network
    motion_extractor --> lmdm
    hubert --> lmdm
    lmdm --> warping_network
    warping_network --> spade_decoder
    spade_decoder --> stitching_network
    
    face_detection --> motion_extractor
    landmark_models --> motion_extractor
    face_mesh --> motion_extractor
```

Sources: [core/models/modules/__init__.py:1-6](), [README.md:103-116]()

## Data Flow Through the System

The system processes audio and image inputs through a series of transformations to generate the final talking head video.

### Processing Pipeline Data Flow

```mermaid
flowchart LR
    subgraph "Inputs"
        audio_wav["Audio File (.wav)"]
        source_png["Source Image (.png)"]
        config_pkl["Configuration (.pkl)"]
    end
    
    subgraph "Preprocessing"
        avatar_registrar["AvatarRegistrar"]
        audio_features["Audio Feature Extraction"]
    end
    
    subgraph "Core Processing"
        audio2motion_comp["Audio2Motion"]
        appearance_feat["AppearanceFeatureExtractor"]
        motion_extract["MotionExtractor"]
        lmdm_proc["LMDM Processing"]
        warping_net["WarpingNetwork"]
        spade_dec["SPADEDecoder"]
        stitch_net["StitchingNetwork"]
    end
    
    subgraph "Output"
        video_mp4["Video Output (.mp4)"]
    end
    
    audio_wav --> audio_features
    source_png --> avatar_registrar
    config_pkl --> avatar_registrar
    config_pkl --> audio2motion_comp
    
    avatar_registrar --> appearance_feat
    avatar_registrar --> motion_extract
    audio_features --> audio2motion_comp
    
    audio2motion_comp --> lmdm_proc
    appearance_feat --> warping_net
    motion_extract --> lmdm_proc
    lmdm_proc --> warping_net
    warping_net --> spade_dec
    spade_dec --> stitch_net
    stitch_net --> video_mp4
```

Sources: [README.md:140-158](), [core/models/modules/__init__.py:1-6]()

## Configuration System Integration

The system uses pickle-based configuration files that contain model parameters, file paths, and processing settings for different model formats.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        cfg_pytorch["v0.4_hubert_cfg_pytorch.pkl"]
        cfg_trt_offline["v0.4_hubert_cfg_trt.pkl"]
        cfg_trt_online["v0.4_hubert_cfg_trt_online.pkl"]
    end
    
    subgraph "Model Directories"
        pytorch_dir["./checkpoints/ditto_pytorch"]
        onnx_dir["./checkpoints/ditto_onnx"]
        trt_dir["./checkpoints/ditto_trt_Ampere_Plus"]
    end
    
    subgraph "Inference Components"
        inference_main["inference.py"]
        avatar_reg_comp["AvatarRegistrar"]
        audio2motion_comp["Audio2Motion"]
    end
    
    cfg_pytorch -.-> pytorch_dir
    cfg_trt_offline -.-> trt_dir
    cfg_trt_online -.-> trt_dir
    
    pytorch_dir --> inference_main
    onnx_dir --> inference_main
    trt_dir --> inference_main
    
    inference_main --> avatar_reg_comp
    inference_main --> audio2motion_comp
```

Sources: [README.md:132-133](), [README.md:100-102](), [README.md:181-182]()

## Component Interaction Model

The system components interact through a well-defined interface that supports all three model formats while maintaining consistent functionality.

### Component Dependencies

```mermaid
graph TD
    subgraph "High-Level Orchestration"
        inference_py["inference.py"]
        parse_cfg["Configuration Parser"]
    end
    
    subgraph "Processing Components"
        avatar_registrar["AvatarRegistrar"]
        audio2motion["Audio2Motion"]
    end
    
    subgraph "Core Neural Networks"
        appearance_extractor["AppearanceFeatureExtractor"]
        motion_extractor["MotionExtractor"]
        warping_network["WarpingNetwork"]
        spade_decoder["SPADEDecoder"]
        stitching_network["StitchingNetwork"]
        lmdm["LMDM"]
    end
    
    subgraph "Auxiliary Systems"
        hubert_model["HuBERT Model"]
        landmark_systems["Landmark Detection"]
        face_detection_sys["Face Detection"]
    end
    
    inference_py --> parse_cfg
    inference_py --> avatar_registrar
    inference_py --> audio2motion
    
    avatar_registrar --> appearance_extractor
    avatar_registrar --> motion_extractor
    avatar_registrar --> face_detection_sys
    avatar_registrar --> landmark_systems
    
    audio2motion --> lmdm
    audio2motion --> hubert_model
    
    appearance_extractor --> warping_network
    motion_extractor --> lmdm
    lmdm --> warping_network
    warping_network --> spade_decoder
    spade_decoder --> stitching_network
```

Sources: [core/models/modules/__init__.py:1-6](), [README.md:103-116](), [README.md:185-197]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/atomic_components/cfg.py](core/atomic_components/cfg.py)

</details>



The Ditto Talking Head synthesis system uses a centralized configuration mechanism to manage settings for its various components. This page documents how the configuration system is structured, how it's loaded at runtime, and how it orchestrates the different parts of the system.

For information about converting models for use with this system, see [Model Conversion](#2.1).

## Overview

The configuration system is based on Python pickle files that store settings for all components in a structured format. These configurations control everything from model paths to model-specific parameters used during inference. The system allows for both offline and online configurations, with separate files for each use case.

```mermaid
flowchart TD
    subgraph "Configuration Flow"
        A["Configuration PKL File"] -->|"load_pkl()"| B["Raw Configuration Dictionary"]
        B -->|"parse_cfg()"| C["Parsed Configuration"]
        C --> D1["Avatar Registrar Config"]
        C --> D2["Condition Handler Config"]
        C --> D3["LMDM Config"]
        C --> D4["Stitch Network Config"]
        C --> D5["Warp Network Config"]
        C --> D6["Decoder Config"]
        C --> D7["Wav2Feat Config"]
        C --> D8["Default Parameters"]
    end
```

Sources: [core/atomic_components/cfg.py:1-98]()

## Configuration Files

The Ditto system comes with two pre-configured pickle files located in the `checkpoints/ditto_cfg` directory:

- `v0.4_hubert_cfg_trt.pkl`: Offline processing configuration
- `v0.4_hubert_cfg_trt_online.pkl`: Online/real-time processing configuration

These files contain all necessary parameters for running the Ditto talking head synthesis system with different operational modes.

## Configuration Structure

Each configuration file contains a hierarchical dictionary with the following main sections:

```mermaid
classDiagram
    class "Configuration PKL" {
        +base_cfg
        +audio2motion_cfg
        +default_kwargs
    }
    
    class "base_cfg" {
        +insightface_det_cfg
        +landmark106_cfg
        +landmark203_cfg
        +landmark478_cfg
        +appearance_extractor_cfg
        +motion_extractor_cfg
        +stitch_network_cfg
        +warp_network_cfg
        +decoder_cfg
        +hubert_cfg
        +wavlm_cfg
    }
    
    class "audio2motion_cfg" {
        +model_path
        +device
        +motion_feat_dim
        +audio_feat_dim
        +seq_frames
        +use_emo
        +use_sc
        +use_eye_open
        +use_eye_ball
        +w2f_type
    }
    
    class "default_kwargs" {
        +sampling_timesteps
        +n_frames
        +overlap_v2
        +drive_eye
        +emo
        +(other runtime parameters)
    }
    
    "Configuration PKL" --> "base_cfg"
    "Configuration PKL" --> "audio2motion_cfg"
    "Configuration PKL" --> "default_kwargs"
```

Sources: [core/atomic_components/cfg.py:11-98](), [README.md:97-101]()

## Configuration Loading and Parsing

The configuration system provides two main functions:

1. `load_pkl(pkl)`: Loads a pickle file into memory
2. `parse_cfg(cfg_pkl, data_root, replace_cfg=None)`: Processes the configuration and resolves all paths

The `parse_cfg` function is the central component for handling configurations. It:

1. Loads the raw configuration from a pickle file
2. Resolves all model paths to absolute paths
3. Organizes settings into component-specific configurations
4. Optionally applies configuration overrides (for debugging)
5. Returns a list of component configurations

```mermaid
flowchart TD
    A["parse_cfg()"] -->|"Input"| B["cfg_pkl: Path to pickle file"]
    A -->|"Input"| C["data_root: Model directory root"]
    A -->|"Input"| D["replace_cfg: Optional overrides"]
    
    A -->|"Process"| E["1. Load from pickle"]
    E --> F["2. Apply optional overrides"]
    F --> G["3. Resolve file paths"]
    G --> H["4. Extract component configs"]
    
    H -->|"Output"| I["List of component configurations"]
    
    I --> J1["avatar_registrar_cfg"]
    I --> J2["condition_handler_cfg"]
    I --> J3["lmdm_cfg"]
    I --> J4["stitch_network_cfg"]
    I --> J5["warp_network_cfg"]
    I --> J6["decoder_cfg"]
    I --> J7["wav2feat_cfg"]
    I --> J8["default_kwargs"]
```

Sources: [core/atomic_components/cfg.py:11-98]()

## Path Resolution

The configuration system automatically handles path resolution to ensure all model files can be found correctly. The `_check_path` helper function in `parse_cfg` checks if a path is already a valid file path. If not, it joins the path with the specified `data_root` to create an absolute path.

```python
def _check_path(p):
    if os.path.isfile(p):
        return p
    else:
        return os.path.join(data_root, p)
```

The configuration system provides special handling for the `landmark478_cfg` configuration, which requires multiple model paths. While most base configurations have a single `model_path` that gets resolved, `landmark478_cfg` has three separate paths that may need resolution: `task_path`, `blaze_face_model_path`, and `face_mesh_model_path`. The system checks if each of these keys exists and has a value before applying path resolution to them individually.

This ensures that model paths work correctly regardless of the current working directory.

Sources: [core/atomic_components/cfg.py:13-17](), [core/atomic_components/cfg.py:36-42]()

## Component Configuration Mapping

The configuration system maps sections of the configuration file to specific components in the Ditto system:

| Component | Configuration Source | Description |
|-----------|---------------------|-------------|
| Avatar Registrar | base_cfg | Handles face detection and registration |
| Condition Handler | audio2motion_cfg | Manages conditioning information |
| LMDM | audio2motion_cfg | Latent Motion Diffusion Model for audio-to-motion |
| Stitch Network | base_cfg | Neural network for image stitching |
| Warp Network | base_cfg | Neural network for image warping |
| Decoder | base_cfg | Decodes features to output frames |
| Wav2Feat | base_cfg | Converts audio to features (HuBERT or WavLM) |

Each component configuration contains the necessary parameters and model paths for that component to function correctly.

Sources: [core/atomic_components/cfg.py:44-87]()

## Using the Configuration System

When running inference, the configuration is loaded and parsed as follows:

```python
# Example usage in inference.py
cfg_pkl = args.cfg_pkl  # Path to the configuration pickle file
data_root = args.data_root  # Root directory containing TensorRT models

# Parse the configuration
avatar_registrar_cfg, condition_handler_cfg, lmdm_cfg, stitch_network_cfg, \
warp_network_cfg, decoder_cfg, wav2feat_cfg, default_kwargs = parse_cfg(cfg_pkl, data_root)

# Initialize components with their respective configurations
avatar_registrar = AvatarRegistrar(**avatar_registrar_cfg)
condition_handler = ConditionHandler(**condition_handler_cfg)
# ... initialize other components ...
```

The parsed configuration is unpacked into component-specific configuration dictionaries, which are then used to initialize each component with the appropriate settings.

Sources: [core/atomic_components/cfg.py:89-98](), [README.md:139-144]()

## Configuration Debugging

The configuration system includes support for debugging through:

1. **Configuration overrides**: The `replace_cfg` parameter in `parse_cfg` allows for overriding specific configuration values at runtime.
2. **Configuration printing**: The `print_cfg` utility function can print configuration details in a readable format, handling different data types appropriately.

```python
# Example of using configuration overrides
replace_cfg = {
    "audio2motion_cfg": {
        "seq_frames": 32  # Override the default sequence frames
    }
}
parsed_configs = parse_cfg(cfg_pkl, data_root, replace_cfg)
```

This feature is particularly useful for experimenting with different parameters without modifying the original configuration files.

Sources: [core/atomic_components/cfg.py:22-29](), [core/atomic_components/cfg.py:101-111]()

## Complete Configuration Flow in Inference Pipeline

The following diagram shows how the configuration system integrates with the overall inference pipeline:

```mermaid
flowchart TD
    A["inference.py"] -->|"Load Config"| B["parse_cfg()"]
    B -->|"Component Configs"| C["Initialize Components"]
    
    C --> D1["AvatarRegistrar"]
    C --> D2["ConditionHandler"]
    C --> D3["Audio2Motion"]
    C --> D4["MotionStitch"]
    C --> D5["WarpNetwork"]
    C --> D6["StitchNetwork"]
    C --> D7["Decoder"]
    
    D1 -->|"Process"| E1["Source Image"]
    D2 -->|"Process"| E2["Audio Features"]
    E1 --> F["Generate Talking Head Video"]
    E2 --> D3
    D3 --> D4
    D4 --> D5
    D5 --> D6
    D6 --> D7
    D7 --> F
    
    G["Command Line Args"] -->|"--cfg_pkl"| B
    G -->|"--data_root"| B
```

Sources: [README.md:136-156](), [core/atomic_components/cfg.py:11-98]()

## Configuration Default Parameters

The configuration includes default runtime parameters in the `default_kwargs` section, which controls aspects like:

- `sampling_timesteps`: Controls the diffusion model sampling process
- `n_frames`: Number of frames to generate
- `overlap_v2`: Frame overlap settings
- `drive_eye`: Whether to animate eye movements
- `emo`: Emotion control parameter

These parameters provide default values that can be used when running inference without explicitly specifying every setting.

Sources: [core/atomic_components/cfg.py:33-33](), [core/atomic_components/cfg.py:97-97]()

---

# Page: Model Formats

# Model Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yaml](environment.yaml)
- [scripts/cvt_onnx_to_trt.py](scripts/cvt_onnx_to_trt.py)

</details>



This document explains the three supported model formats in the Ditto talking head synthesis system: PyTorch, ONNX, and TensorRT. It covers their purposes, directory structures, conversion processes, and performance characteristics.

For information about how these models are configured and loaded, see [Configuration System](#3.1). For details about the individual neural network components, see [Core Components](#4).

## Overview

The Ditto system supports three model formats to provide flexibility across different deployment scenarios:

```mermaid
graph TB
    subgraph "Development & Research"
        PT["PyTorch Models (.pth)"]
        PT_CFG["v0.4_hubert_cfg_pytorch.pkl"]
    end
    
    subgraph "Cross-Platform Deployment"
        ONNX["ONNX Models (.onnx)"]
        PLUGIN["libgrid_sample_3d_plugin.so"]
    end
    
    subgraph "GPU-Optimized Production"
        TRT["TensorRT Engines (.engine)"]
        TRT_CFG_OFF["v0.4_hubert_cfg_trt.pkl"]
        TRT_CFG_ON["v0.4_hubert_cfg_trt_online.pkl"]
    end
    
    PT --> ONNX
    ONNX --> TRT
    
    PT -.-> PT_CFG
    ONNX -.-> PLUGIN
    TRT -.-> TRT_CFG_OFF
    TRT -.-> TRT_CFG_ON
    
    CVT["cvt_onnx_to_trt.py"]
    ONNX --> CVT
    CVT --> TRT
```

**Model Format Comparison**

| Format | Purpose | Precision | Hardware Requirements | Performance |
|--------|---------|-----------|----------------------|-------------|
| PyTorch | Development, Research | FP32 | CPU/GPU | Baseline |
| ONNX | Cross-platform deployment | FP32 | CPU/GPU | Moderate |
| TensorRT | Production optimization | FP16/FP32 | NVIDIA GPU | Highest |

Sources: [README.md:97-130](), [README.md:177-198](), [scripts/cvt_onnx_to_trt.py:116]()

## PyTorch Format

PyTorch models are used for development and research purposes. They provide the most flexibility for model modification and debugging.

### Directory Structure

```mermaid
graph TB
    subgraph "ditto_pytorch"
        subgraph "models"
            AE_PT["appearance_extractor.pth"]
            DEC_PT["decoder.pth"]
            LMDM_PT["lmdm_v0.4_hubert.pth"]
            ME_PT["motion_extractor.pth"]
            SN_PT["stitch_network.pth"]
            WN_PT["warp_network.pth"]
        end
        
        subgraph "aux_models"
            DET106["2d106det.onnx"]
            DET10G["det_10g.onnx"]
            FL_TASK["face_landmarker.task"]
            HUBERT_STREAM["hubert_streaming_fix_kv.onnx"]
            LM203["landmark203.onnx"]
        end
    end
    
    subgraph "Configuration"
        PT_CONFIG["v0.4_hubert_cfg_pytorch.pkl"]
    end
    
    PT_CONFIG -.-> AE_PT
    PT_CONFIG -.-> DEC_PT
    PT_CONFIG -.-> LMDM_PT
    PT_CONFIG -.-> ME_PT
    PT_CONFIG -.-> SN_PT
    PT_CONFIG -.-> WN_PT
```

### Core Neural Network Models

The main PyTorch models include:

- `appearance_extractor.pth` - Extracts visual features from source images
- `motion_extractor.pth` - Extracts motion features from driving sequences  
- `lmdm_v0.4_hubert.pth` - Latent Motion Diffusion Model for audio-to-motion generation
- `warp_network.pth` - Warps appearance features based on motion
- `decoder.pth` - Generates final RGB frames using SPADE architecture
- `stitch_network.pth` - Composites generated results back to original image

### Auxiliary Models

Note that auxiliary models in the PyTorch format directory are still stored as ONNX files, as they don't require training:

- `2d106det.onnx` - 106-point facial landmark detector
- `det_10g.onnx` - Face detection model
- `face_landmarker.task` - MediaPipe face landmark model
- `hubert_streaming_fix_kv.onnx` - Streaming HuBERT for audio feature extraction
- `landmark203.onnx` - 203-point facial landmark detector

Sources: [README.md:177-198]()

## ONNX Format

ONNX models provide cross-platform compatibility and serve as an intermediate format for TensorRT conversion.

### Directory Structure

```mermaid
graph TB
    subgraph "ditto_onnx"
        subgraph "Core Models"
            AE_ONNX["appearance_extractor.onnx"]
            DEC_ONNX["decoder.onnx"]
            LMDM_ONNX["lmdm_v0.4_hubert.onnx"]
            ME_ONNX["motion_extractor.onnx"]
            SN_ONNX["stitch_network.onnx"]
            WN_ONNX["warp_network.onnx"]
        end
        
        subgraph "Auxiliary Models"
            BF_ONNX["blaze_face.onnx"]
            FM_ONNX["face_mesh.onnx"]
            HUB_ONNX["hubert.onnx"]
            INS_ONNX["insightface_det.onnx"]
            LM106_ONNX["landmark106.onnx"]
            LM203_ONNX["landmark203.onnx"]
        end
        
        subgraph "Plugin"
            GRID_PLUGIN["libgrid_sample_3d_plugin.so"]
        end
    end
    
    WN_ONNX -.-> GRID_PLUGIN
```

### Special Considerations

The ONNX format includes a custom plugin for grid sampling operations:

- `libgrid_sample_3d_plugin.so` - TensorRT plugin for 3D grid sampling in `warp_network.onnx`
- Required for proper warping operations during TensorRT conversion

Sources: [README.md:97-130](), [scripts/cvt_onnx_to_trt.py:28-106]()

## TensorRT Format

TensorRT engines provide maximum performance for NVIDIA GPU deployment with optimized precision and memory usage.

### Directory Structure and Precision

```mermaid
graph TB
    subgraph "ditto_trt_Ampere_Plus"
        subgraph "FP16 Models"
            AE_TRT["appearance_extractor_fp16.engine"]
            BF_TRT["blaze_face_fp16.engine"]
            DEC_TRT["decoder_fp16.engine"]
            FM_TRT["face_mesh_fp16.engine"]
            INS_TRT["insightface_det_fp16.engine"]
            LM106_TRT["landmark106_fp16.engine"]
            LM203_TRT["landmark203_fp16.engine"]
            SN_TRT["stitch_network_fp16.engine"]
            WN_TRT["warp_network_fp16.engine"]
        end
        
        subgraph "FP32 Models"
            HUB_TRT["hubert_fp32.engine"]
            LMDM_TRT["lmdm_v0.4_hubert_fp32.engine"]
            ME_TRT["motion_extractor_fp32.engine"]
        end
    end
    
    subgraph "Hardware Compatibility"
        AMPERE["Ampere+ Architecture"]
        CUSTOM["Custom Hardware"]
    end
    
    AE_TRT -.-> AMPERE
    WN_TRT -.-> CUSTOM
```

### Precision Strategy

The system uses mixed precision for optimal performance:

| Model Type | Precision | Reason |
|------------|-----------|---------|
| `appearance_extractor` | FP16 | Visual features tolerate reduced precision |
| `decoder` | FP16 | RGB generation benefits from speed |
| `stitch_network` | FP16 | Composition operations are fast |
| `warp_network` | FP16 | Geometric operations optimized |
| `motion_extractor` | FP32 | Motion analysis requires precision |
| `hubert` | FP32 | Audio features need full precision |
| `lmdm_v0.4_hubert` | FP32 | Diffusion models require stability |

### Hardware Compatibility

TensorRT engines are hardware-specific:

- `ditto_trt_Ampere_Plus/` - Pre-built for Ampere+ architecture (RTX 30xx, A100, etc.)
- Custom engines required for older hardware via `cvt_onnx_to_trt.py`

Sources: [README.md:117-130](), [scripts/cvt_onnx_to_trt.py:116](), [scripts/cvt_onnx_to_trt.py:63-72]()

## Model Conversion Process

The conversion from ONNX to TensorRT is handled by `cvt_onnx_to_trt.py`:

```mermaid
graph LR
    subgraph "Input"
        ONNX_DIR["ONNX Directory"]
        PLUGIN_SO["libgrid_sample_3d_plugin.so"]
    end
    
    subgraph "Conversion Process"
        CVT_SCRIPT["cvt_onnx_to_trt.py"]
        POLYGRAPHY["polygraphy convert"]
        TRT_BUILD["TensorRT Builder"]
    end
    
    subgraph "Output"
        TRT_DIR["TensorRT Directory"]
        ENGINE_FILES["*.engine files"]
    end
    
    ONNX_DIR --> CVT_SCRIPT
    PLUGIN_SO --> CVT_SCRIPT
    CVT_SCRIPT --> POLYGRAPHY
    CVT_SCRIPT --> TRT_BUILD
    POLYGRAPHY --> TRT_DIR
    TRT_BUILD --> ENGINE_FILES
    
    subgraph "Special Cases"
        WARP["warp_network.onnx"]
        GRID_SAMPLE["Custom Grid Sample"]
    end
    
    WARP --> GRID_SAMPLE
    GRID_SAMPLE --> TRT_BUILD
```

### Conversion Commands

**General Model Conversion:**
```bash
python scripts/cvt_onnx_to_trt.py \
    --onnx_dir "./checkpoints/ditto_onnx" \
    --trt_dir "./checkpoints/ditto_trt_custom"
```

**Model-Specific Settings:**

The conversion script applies different settings based on model type:

- **FP16 Models:** Most models except `motion_extractor`, `hubert`, and `lmdm_*`
- **FP32 Models:** `motion_extractor`, `hubert`, `lmdm_*` models
- **Special Plugin:** `warp_network` requires custom grid sample plugin
- **Dynamic Shapes:** `hubert` and `wavlm` models support variable input lengths

### Hardware Compatibility Detection

The script automatically detects GPU architecture:

```python
cap = torch.cuda.get_device_capability()
if cap[0] >= 8:
    compatible = True  # Ampere+ architecture
else:
    compatible = False  # Older architecture
```

Sources: [scripts/cvt_onnx_to_trt.py:6-26](), [scripts/cvt_onnx_to_trt.py:108-146](), [scripts/cvt_onnx_to_trt.py:63-72]()

## Configuration Files

Each model format has specific configuration files:

```mermaid
graph TB
    subgraph "Configuration Types"
        PT_CFG["v0.4_hubert_cfg_pytorch.pkl"]
        TRT_OFF["v0.4_hubert_cfg_trt.pkl"]
        TRT_ON["v0.4_hubert_cfg_trt_online.pkl"]
    end
    
    subgraph "Usage Context"
        DEV["Development/Research"]
        BATCH["Batch Processing"]
        STREAM["Real-time Streaming"]
    end
    
    PT_CFG --> DEV
    TRT_OFF --> BATCH
    TRT_ON --> STREAM
    
    subgraph "Model Format"
        PYTORCH["PyTorch Models"]
        TENSORRT["TensorRT Engines"]
    end
    
    PT_CFG -.-> PYTORCH
    TRT_OFF -.-> TENSORRT
    TRT_ON -.-> TENSORRT
```

### Configuration Usage

- **PyTorch Config:** `v0.4_hubert_cfg_pytorch.pkl` - Used with PyTorch models for development
- **TensorRT Offline Config:** `v0.4_hubert_cfg_trt.pkl` - Used for batch processing with TensorRT
- **TensorRT Online Config:** `v0.4_hubert_cfg_trt_online.pkl` - Optimized for real-time streaming

The configuration files are loaded by the main inference pipeline and contain model paths, input/output specifications, and runtime parameters specific to each format.

Sources: [README.md:132-133](), [README.md:101-102]()

## Performance Considerations

### Format Selection Guidelines

Choose the appropriate format based on your use case:

1. **PyTorch** - Use for model development, research, or when you need to modify the models
2. **ONNX** - Use for cross-platform deployment or as an intermediate format
3. **TensorRT** - Use for production deployment on NVIDIA GPUs where performance is critical

### Memory and Speed Trade-offs

- **PyTorch:** Highest memory usage, moderate speed, full precision
- **ONNX:** Moderate memory usage, good cross-platform compatibility
- **TensorRT:** Lowest memory usage, highest speed, mixed precision optimization

### Hardware Requirements

- **PyTorch/ONNX:** CPU or GPU support
- **TensorRT:** NVIDIA GPU required, Ampere+ architecture recommended for pre-built engines

Sources: [README.md:160-169](), [scripts/cvt_onnx_to_trt.py:7-11]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/atomic_components/avatar_registrar.py](core/atomic_components/avatar_registrar.py)
- [core/models/modules/__init__.py](core/models/modules/__init__.py)

</details>



This page provides a technical overview of the core components that make up the Ditto talking head synthesis system. These components work together in a pipeline to transform audio input and a source image into a realistic talking head video. For detailed information about individual components, please refer to their dedicated pages: [Avatar Registration](#4.1), [Audio to Motion Conversion](#4.2), [Motion Stitching](#4.3), [Neural Networks](#4.4), and [Decoding and Rendering](#4.5).

## System Component Architecture

The Ditto system consists of several interconnected components that form a processing pipeline. The following diagram illustrates the high-level architecture and relationships between these components:

```mermaid
graph TD
    subgraph "Input Processing"
        Audio["Audio Input"] --> AudioFeatureExtractor["AudioFeatureExtractor<br>(Hubert/WavLM)"]
        Image["Source Image"] --> AvatarRegistrar["AvatarRegistrar"]
    end
    
    subgraph "Motion Generation"
        AudioFeatureExtractor --> ConditionHandler["ConditionHandler"]
        ConditionHandler --> Audio2Motion["Audio2Motion<br>(LMDM)"]
        Audio2Motion --> MotionStitch["MotionStitch"]
    end
    
    subgraph "Feature Processing"
        AvatarRegistrar --> AppearanceExtractor["AppearanceExtractor"]
        AppearanceExtractor --> |"Appearance Features"| WarpNetwork["WarpNetwork"]
        MotionStitch --> |"Motion Parameters"| WarpNetwork
        WarpNetwork --> |"Warped Features"| StitchNetwork["StitchNetwork"]
        StitchNetwork --> |"Stitched Features"| Decoder["Decoder"]
    end
    
    subgraph "Output Generation"
        Decoder --> |"Generated Frames"| PutBack["PutBack"]
        Image --> |"Background"| PutBack
        PutBack --> Video["Output Video"]
    end
```

Sources: [README.md:1-185]()

## Core Component Descriptions

### AudioFeatureExtractor

The AudioFeatureExtractor component processes the input audio using Hubert or WavLM models to extract audio features. These features capture the semantic information in speech that will later be used to generate facial motion.

### AvatarRegistrar

The AvatarRegistrar processes the source image to extract facial landmarks and appearance information. It handles face detection using either BlazeFace or InsightFace models and prepares the image for animation.

```mermaid
classDiagram
    class AvatarRegistrar {
        +register(source_path, max_dim, n_frames)
        +__call__(source_path, max_dim, n_frames)
    }
```

### ConditionHandler

The ConditionHandler processes audio features with conditioning information, such as emotion settings or eye behavior control. It prepares the audio features to be usable by the Audio2Motion component.

```mermaid
classDiagram
    class ConditionHandler {
        +setup(setup_info, emo, eye_f0_mode)
        +__call__(aud_feat, idx, emo)
    }
```

### Audio2Motion

The Audio2Motion component converts conditioned audio features into motion parameters using a Latent Motion Diffusion Model (LMDM). This is a key component that translates speech patterns into facial movements.

```mermaid
classDiagram
    class Audio2Motion {
        +setup(x_s_info, overlap_v2, sampling_timesteps)
        +__call__(aud_cond, res_kp_seq)
        +cvt_fmt(res_kp_seq)
    }
```

### MotionStitch

The MotionStitch component processes the motion parameters generated by Audio2Motion and prepares them for use by the WarpNetwork. It handles the stitching of motion sequences for continuous animation.

```mermaid
classDiagram
    class MotionStitch {
        +setup(N_d, use_d_keys, relative_d, drive_eye)
        +__call__(x_s_info, x_d_info)
        +set_Nd(N_d)
    }
```

### WarpNetwork

The WarpNetwork is a neural network component that warps 3D features based on source and driving keypoints. It's responsible for transforming the appearance of the source image according to the motion parameters.

```mermaid
classDiagram
    class WarpNetwork {
        +__init__(model_path, device)
        +__call__(feature_3d, kp_source, kp_driving)
    }
```

Sources: [core/models/warp_network.py:1-36]()

### StitchNetwork

The StitchNetwork takes the warped features from the WarpNetwork and further processes them to create a cohesive output. It handles the stitching of transformed features based on the source and driving keypoints.

```mermaid
classDiagram
    class StitchNetwork {
        +__init__(model_path, device)
        +__call__(kp_source, kp_driving)
    }
```

Sources: [core/models/stitch_network.py:1-31]()

### Decoder

The Decoder transforms the stitched features into RGB images. It's the final neural network in the processing pipeline that generates the animated facial frames.

### PutBack

The PutBack component composites the generated facial frames with the original background image to create the final video output. It handles the seamless integration of the animated face into the source image context.

## Component Data Flow and Dependencies

This diagram illustrates the data flow between components and their interactions in the processing pipeline:

```mermaid
flowchart LR
    Audio["Audio Input<br>(WAV file)"] --> AudioFeatureExtractor
    AudioFeatureExtractor --> |"Audio Features"| ConditionHandler
    ConditionHandler --> |"Conditioned Features"| Audio2Motion
    Audio2Motion --> |"Motion Parameters"| MotionStitch
    
    Image["Source Image<br>(PNG/JPG)"] --> AvatarRegistrar
    AvatarRegistrar --> |"Facial Landmarks"| MotionStitch
    AvatarRegistrar --> AppearanceExtractor
    AppearanceExtractor --> |"Appearance Features"| WarpNetwork
    
    MotionStitch --> |"Processed Motion"| WarpNetwork
    WarpNetwork --> |"Warped Features"| StitchNetwork
    StitchNetwork --> |"Stitched Features"| Decoder
    Decoder --> |"Generated Frames"| PutBack
    Image --> |"Background"| PutBack
    PutBack --> Video["Output Video<br>(MP4)"]
```

## Model Loading and Execution

Each component in the Ditto system follows a similar pattern for model loading and execution. The system supports multiple backend types:

1. ONNX models
2. TensorRT engines (converted from ONNX for optimized inference)
3. PyTorch models (for development)

```
Table: Component Model Types and Execution Paths

| Component             | Model File                     | Supported Backends   |
|-----------------------|--------------------------------|----------------------|
| AudioFeatureExtractor | hubert.onnx/engine            | ONNX, TensorRT       |
| AvatarRegistrar       | blaze_face.onnx/engine        | ONNX, TensorRT       |
|                       | insightface_det.onnx/engine   | ONNX, TensorRT       |
|                       | landmark106.onnx/engine       | ONNX, TensorRT       |
|                       | landmark203.onnx/engine       | ONNX, TensorRT       |
| AppearanceExtractor   | appearance_extractor.onnx/engine | ONNX, TensorRT    |
| Audio2Motion          | lmdm_v0.4_hubert.onnx/engine  | ONNX, TensorRT       |
| WarpNetwork           | warp_network.onnx/engine      | ONNX, TensorRT, PyTorch |
| StitchNetwork         | stitch_network.onnx/engine    | ONNX, TensorRT, PyTorch |
| Decoder               | decoder.onnx/engine           | ONNX, TensorRT       |
```

Each component follows a similar pattern for inference execution, as shown in the WarpNetwork implementation:

1. For ONNX models: Call the model's `run()` method with input data
2. For TensorRT models: Set up inputs, call `infer()`, and retrieve outputs from buffer
3. For PyTorch models: Convert numpy inputs to tensors, call the model, and convert outputs back to numpy

Sources: [core/models/warp_network.py:14-35](), [core/models/stitch_network.py:14-30]()

## Configuration System

The components are configured through a comprehensive configuration system that defines their behaviors and interactions. The configuration is stored in `.pkl` files and loaded at runtime:

```
./checkpoints/ditto_cfg/
├── v0.4_hubert_cfg_trt.pkl       # Offline configuration
└── v0.4_hubert_cfg_trt_online.pkl # Online configuration
```

For more details about the configuration system, see [Configuration System](#3.1).

## Summary

The Ditto talking head synthesis system consists of interconnected components that form a processing pipeline from audio and image inputs to animated video output. The key components include:

1. Input processing (AudioFeatureExtractor, AvatarRegistrar)
2. Motion generation (ConditionHandler, Audio2Motion, MotionStitch)
3. Feature processing (WarpNetwork, StitchNetwork, Decoder)
4. Output generation (PutBack)

These components are implemented as Python classes that load and execute neural network models in various backends (ONNX, TensorRT, PyTorch). The system is highly configurable through a configuration system that defines the behavior and interactions of these components.

For more detailed information about individual components, please refer to their dedicated pages.

---

# Page: Avatar Registration

# Avatar Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/atomic_components/avatar_registrar.py](core/atomic_components/avatar_registrar.py)

</details>



## Purpose and Scope

Avatar Registration is a core component of the Ditto talking head synthesis system that processes source images or videos to extract the necessary information for avatar animation. This component analyzes the source media, detects facial landmarks, and extracts appearance features that will later be used in the animation process. For information about how this extracted information is used to generate motion, see page 4.2.

## Overview

The Avatar Registration process converts a source image or video into a structured data representation that captures the visual appearance and facial structure of the subject. This data is later used as the foundation for the talking head synthesis.

```mermaid
flowchart LR
    subgraph "Avatar Registration Process"
        Input["Source Image/Video"] --> Loader["load_source_frames()"]
        Loader --> |"RGB Frames"| Registrar["AvatarRegistrar"]
        Registrar --> |"For each frame"| S2I["Source2Info"]
        S2I --> Detection["Face Detection"]
        Detection --> Landmarks["Landmark Extraction"]
        Landmarks --> Appearance["Appearance Extraction"]
        Appearance --> Motion["Motion Features"]
        
        Motion --> |"Collects all"| AvatarInfo["Avatar Information"]
    end
    
    AvatarInfo --> |"x_s_info_lst,\nf_s_lst,\nM_c2o_lst,\neye_open_lst,\neye_ball_lst"| Output["Registration Result"]
```

Sources: [core/atomic_components/avatar_registrar.py:39-101]()

## Components and Data Flow

The Avatar Registration system consists of two primary components:

1. **Source Frame Loader**: Handles loading and preprocessing of the source media
2. **AvatarRegistrar**: Processes the frames to extract avatar information

```mermaid
classDiagram
    class AvatarRegistrar {
        +__init__(insightface_det_cfg, landmark106_cfg, landmark203_cfg, landmark478_cfg, appearance_extractor_cfg, motion_extractor_cfg)
        +register(source_path, max_dim, n_frames)
        +__call__(source_path, max_dim, n_frames)
    }
    
    class Source2Info {
        +__call__(rgb, last_lmk, **kwargs)
    }
    
    class load_source_frames {
        +load_source_frames(source_path, max_dim, n_frames)
    }
    
    AvatarRegistrar --> Source2Info: uses
    AvatarRegistrar --> load_source_frames: uses
```

Sources: [core/atomic_components/avatar_registrar.py:39-101]()

### Source Frame Loading

The source frame loading process handles different types of input media (either images or videos) and prepares them for processing:

1. Determines if the source is an image or video
2. Loads and optionally resizes frames to fit within the specified maximum dimension
3. Returns a list of RGB frames along with a flag indicating whether the source was an image

```mermaid
flowchart TD
    Start["load_source_frames()"] --> CheckType{"is_image() or is_video()?"}
    CheckType -->|"Image"| LoadImg["load_image()"]
    CheckType -->|"Video"| LoadVid["load_video()"]
    CheckType -->|"Neither"| Error["Raise ValueError"]
    
    LoadImg --> CheckSize["check_resize()"]
    LoadVid --> |"For each frame"| CheckSize
    
    CheckSize --> |"If needed"| Resize["cv2.resize()"]
    Resize --> Return["Return rgb_list, is_image_flag"]
    CheckSize --> |"If no resize needed"| Return
```

Sources: [core/atomic_components/avatar_registrar.py:1-5]()

### Avatar Registrar

The `AvatarRegistrar` class is responsible for extracting avatar information from the source frames:

1. Initializes with configurations for face detection, landmark extraction, and feature extraction
2. Processes each frame using `Source2Info` to extract facial information
3. Collects and organizes the extracted data into a structured format

#### Key Method: `register()`

The `register()` method is the main entry point for avatar registration:

The method implementation can be found in [core/atomic_components/avatar_registrar.py:61-98]().

The registration process follows these key steps:
1. Load source frames using `load_source_frames`
2. Initialize data structure with empty lists for each type of extracted information
3. Process each frame through `Source2Info` to extract facial data
4. Collect extracted information into structured lists
5. Store additional metadata including reference keypoints (`sc`) and source type flag

Sources: [core/atomic_components/avatar_registrar.py:61-98]()

## Extracted Avatar Information

The avatar registration process extracts and organizes the following information:

| Key | Description |
|-----|-------------|
| `x_s_info_lst` | List of keypoint information for each frame |
| `f_s_lst` | List of facial features for each frame |
| `M_c2o_lst` | List of transformation matrices from cropped to original image space |
| `eye_open_lst` | List of eye openness information for each frame |
| `eye_ball_lst` | List of eyeball position information for each frame |
| `sc` | Flattened keypoints from the first frame (used as a reference) |
| `is_image_flag` | Boolean indicating whether the source was an image |
| `img_rgb_lst` | List of original RGB frames |

Sources: [core/atomic_components/avatar_registrar.py:76-96]()

## Registration Process Details

```mermaid
sequenceDiagram
    participant Client
    participant AvatarRegistrar
    participant loader as "load_source_frames()"
    participant Source2Info
    
    Client->>AvatarRegistrar: register(source_path, max_dim, n_frames)
    AvatarRegistrar->>loader: load_source_frames(source_path, max_dim, n_frames)
    loader-->>AvatarRegistrar: rgb_list, is_image_flag
    
    loop For each RGB frame
        AvatarRegistrar->>Source2Info: __call__(rgb, last_lmk, **kwargs)
        Source2Info-->>AvatarRegistrar: info dictionary
        AvatarRegistrar->>AvatarRegistrar: Collect info into source_info
    end
    
    AvatarRegistrar->>AvatarRegistrar: Add sc, is_image_flag, img_rgb_lst
    AvatarRegistrar-->>Client: source_info dictionary
```

Sources: [core/atomic_components/avatar_registrar.py:61-98](), [core/atomic_components/loader.py:73-83]()

## Integration with the Ditto Talking Head System

The Avatar Registration component fits into the larger Ditto talking head synthesis system as follows:

```mermaid
flowchart LR
    subgraph "Ditto Pipeline"
        direction LR
        Input["User Input"] --> SourceImg["Source Image/Video"]
        Input --> AudioInput["Audio Input"]
        
        SourceImg --> AvatarReg["AvatarRegistrar.register()"]
        AudioInput --> AudioFeat["Audio Feature Extraction"]
        
        AvatarReg --> |"source_info dict"| WarpNet["Warp Network"]
        AudioFeat --> A2M["Audio2Motion"]
        A2M --> |"Motion Parameters"| MotStitch["Motion Stitching"]
        MotStitch --> |"Motion Data"| WarpNet
        
        WarpNet --> |"Warped Features"| StitchNet["Stitch Network"]
        StitchNet --> |"Stitched Features"| Decoder["Decoder"]
        Decoder --> |"Generated Frames"| PutBack["PutBack"]
        SourceImg --> |"Background"| PutBack
        PutBack --> Output["Final Animation"]
    end
```

Sources: [core/atomic_components/avatar_registrar.py:39-101]()

## Additional Details

### Frame Loading and Resizing

The `load_source_frames` function handles both image and video sources and ensures they meet the system requirements:

1. Detects the type of the input file (image or video)
2. Loads the content using appropriate methods
3. Resizes frames if necessary to:
   - Fit within the specified maximum dimension
   - Ensure dimensions are divisible by 2 (for video processing compatibility)

```mermaid
flowchart TD
    CheckResize["check_resize(h, w, max_dim, division)"] --> MaxDimCheck{"max_dim > 0 AND\nmax(h,w) > max_dim?"}
    MaxDimCheck -->|"Yes"| AspectRatio{"h > w?"}
    MaxDimCheck -->|"No"| NoResize["Keep original dimensions"]
    
    AspectRatio -->|"Yes"| ResizeHeight["new_h = max_dim\nnew_w = w * max_dim / h"]
    AspectRatio -->|"No"| ResizeWidth["new_w = max_dim\nnew_h = h * max_dim / w"]
    
    ResizeHeight --> DivCheck
    ResizeWidth --> DivCheck
    NoResize --> DivCheck
    
    DivCheck["Check if divisible by division"] --> Return["Return new_h, new_w, rsz_flag"]
```

Sources: [core/atomic_components/avatar_registrar.py:3]()

### Smoothing Avatar Information

For video sources, the extracted information can be smoothed to reduce jitter:

The `smooth_x_s_info_lst` function applies temporal smoothing to reduce jitter in video sequences using a mean filter with configurable kernel size. The implementation is available in [core/atomic_components/avatar_registrar.py:19-36](), with the underlying `_mean_filter` function in [core/atomic_components/avatar_registrar.py:7-16]().

The smoothing process:
1. Applies mean filtering to all keys except those in `ignore_keys`
2. Uses a kernel size of `smo_k` (default 13) for temporal averaging
3. Reconstructs the smoothed information into the original data structure format

Sources: [core/atomic_components/avatar_registrar.py:7-36]()

## Configuration Options

The `AvatarRegistrar` is initialized with several configuration parameters:

1. `insightface_det_cfg`: Configuration for the InsightFace face detector
2. `landmark106_cfg`, `landmark203_cfg`, `landmark478_cfg`: Configurations for different landmark detectors
3. `appearance_extractor_cfg`: Configuration for appearance feature extraction
4. `motion_extractor_cfg`: Configuration for motion feature extraction

The `register` method also accepts additional keyword arguments that can customize the registration process:

- `crop_scale`: Controls the scale of the face crop (default: 2.3)
- `crop_vx_ratio`: Horizontal shift of the crop center (default: 0)
- `crop_vy_ratio`: Vertical shift of the crop center (default: -0.125)
- `crop_flag_do_rot`: Whether to correct rotation (default: True)

Sources: [core/atomic_components/avatar_registrar.py:43-59](), [core/atomic_components/avatar_registrar.py:68-74]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/atomic_components/audio2motion.py](core/atomic_components/audio2motion.py)
- [core/aux_models/modules/hubert_stream.py](core/aux_models/modules/hubert_stream.py)

</details>



This page documents the audio processing pipeline in the Ditto talking head synthesis system. The audio processing module is responsible for converting raw audio input into motion sequences that drive facial animation. This involves two main components: audio feature extraction using HuBERT models and audio-to-motion conversion through the LMDM (Latent Motion Diffusion Model).

For information about the subsequent motion generation and image synthesis stages, see [Motion Generation](#4.3) and [Image Synthesis](#4.5).

## Overview

The audio processing pipeline transforms raw audio waveforms into structured motion data that controls facial expressions, head pose, and lip movements. The system uses a two-stage approach:

1. **Audio Feature Extraction**: Raw audio is processed by a HuBERT model to extract semantic audio features
2. **Audio-to-Motion Conversion**: Audio features are fed into an LMDM model to generate motion sequences

```mermaid
graph LR
    A["Raw Audio (.wav)"] --> B["HubertStreamingONNX"]
    B --> C["Audio Features (1024+35 dim)"]
    C --> D["Audio2Motion"]
    D --> E["Motion Sequence (265 dim)"]
    E --> F["Motion Dictionary"]
    F --> G["Facial Animation"]
```

**Audio Processing Pipeline**

Sources: [core/aux_models/modules/hubert_stream.py:1-22](), [core/atomic_components/audio2motion.py:1-197]()

## Audio Feature Extraction

The `HubertStreamingONNX` class handles audio feature extraction using a HuBERT model optimized for streaming inference. This component processes audio in chunks to extract meaningful semantic features.

### HubertStreamingONNX Implementation

| Component | Description | Input | Output |
|-----------|-------------|--------|--------|
| `HubertStreamingONNX` | ONNX-based HuBERT model for streaming audio processing | Raw audio chunks | Audio feature vectors |
| `forward_chunk()` | Process single audio chunk | Audio values array | Encoded features |

The model initialization supports both CUDA and CPU execution providers, with CUDA preferred for performance:

```mermaid
graph TD
    A["Audio Input"] --> B["HubertStreamingONNX.__init__()"]
    B --> C["ONNX Runtime Session"]
    C --> D["forward_chunk()"]
    D --> E["Audio Features"]
    
    F["Device Selection"] --> G["CUDA Provider"]
    F --> H["CPU Provider"]
    G --> C
    H --> C
```

**HuBERT Audio Processing Architecture**

The `forward_chunk()` method processes audio in the following manner:
- Reshapes input audio to `(1, -1)` format for batch processing
- Runs inference through the ONNX session
- Returns encoded audio features with dimensionality matching the model configuration

Sources: [core/aux_models/modules/hubert_stream.py:5-21]()

## Audio-to-Motion Conversion

The `Audio2Motion` class is the core component that converts audio features into motion sequences using the LMDM model. This class manages the temporal coherence and overlapping of motion sequences for smooth animation.

### Audio2Motion Configuration

The system expects specific configuration parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `motion_feat_dim` | Dimensionality of motion features | 265 |
| `audio_feat_dim` | Dimensionality of audio features | 1024+35 |
| `seq_frames` | Number of frames per sequence | 80 |

### Motion Data Format

The motion data is represented as a structured format with the following components:

```mermaid
graph TB
    A["Motion Vector (265 dim)"] --> B["Scale (1 dim)"]
    A --> C["Pitch (66 dim)"]
    A --> D["Yaw (66 dim)"]
    A --> E["Roll (66 dim)"]
    A --> F["Translation (3 dim)"]
    A --> G["Expression (63 dim)"]
    A --> H["Keypoints (63 dim)"]
    
    I["_cvt_LP_motion_info()"] --> J["Dictionary Format"]
    I --> K["Array Format"]
    J --> A
    K --> A
```

**Motion Data Structure and Conversion**

The `_cvt_LP_motion_info()` function handles conversion between dictionary and array formats, managing the following motion parameters:
- **Scale**: Relative scaling factor (adjusted by subtracting/adding 1)
- **Pitch/Yaw/Roll**: Head rotation parameters (66 dimensions each)
- **Translation**: 3D translation vector
- **Expression**: Facial expression parameters (63 dimensions)
- **Keypoints**: Facial landmark positions (63 dimensions)

Sources: [core/atomic_components/audio2motion.py:16-62]()

## Processing Pipeline

The `Audio2Motion` class implements a sophisticated processing pipeline that handles temporal continuity and overlapping sequences.

### Setup and Initialization

The `setup()` method configures the processing parameters:

```mermaid
graph TD
    A["Audio2Motion.setup()"] --> B["Configure Overlap (overlap_v2)"]
    A --> C["Set Sequence Length (seq_frames)"]
    A --> D["Initialize Fuse Parameters"]
    A --> E["Setup LMDM Model"]
    A --> F["Extract Source Keypoints"]
    
    G["Parameters"] --> H["sampling_timesteps: 50"]
    G --> I["online_mode: bool"]
    G --> J["smo_k_d: 3"]
    G --> K["fix_kp_cond: 0"]
    
    H --> E
    I --> D
    J --> L["Smoothing Kernel"]
    K --> F
```

**Audio2Motion Setup Process**

### Sequence Processing and Fusion

The main processing occurs in the `__call__()` method, which handles:

1. **Motion Prediction**: Uses LMDM to generate motion from audio features
2. **Sequence Fusion**: Blends overlapping sequences for temporal continuity
3. **Smoothing**: Applies temporal smoothing to reduce artifacts
4. **Condition Update**: Updates conditioning for next sequence

```mermaid
graph LR
    A["Audio Condition"] --> B["LMDM Prediction"]
    B --> C["Motion Sequence"]
    C --> D["Sequence Fusion"]
    D --> E["Temporal Smoothing"]
    E --> F["Condition Update"]
    F --> G["Output Motion"]
    
    H["Previous Sequence"] --> D
    I["Overlap Parameters"] --> D
    J["Smoothing Kernel"] --> E
```

**Motion Sequence Processing Flow**

The fusion process handles two modes:
- **Offline Mode**: Full overlap fusion for batch processing
- **Online Mode**: Reduced overlap for real-time streaming

Sources: [core/atomic_components/audio2motion.py:64-183]()

### Temporal Smoothing

The `_smo()` method applies temporal smoothing using a configurable kernel size:

- Applies smoothing only to the first 202 dimensions of motion data
- Uses a sliding window average with configurable kernel size (`smo_k_d`)
- Preserves boundary conditions to avoid artifacts

### Output Format Conversion

The `cvt_fmt()` method converts the internal motion representation to the format expected by downstream components:

- Applies optional value clipping for stability
- Converts array format back to dictionary format
- Generates a list of motion dictionaries for each frame

Sources: [core/atomic_components/audio2motion.py:185-197]()

## Integration with Core System

The audio processing components integrate with the broader system architecture:

```mermaid
graph TB
    A["inference.py"] --> B["Audio2Motion"]
    B --> C["LMDM Model"]
    C --> D["Motion Features"]
    D --> E["WarpNetwork"]
    
    F["HubertStreamingONNX"] --> G["Audio Features"]
    G --> B
    
    H["Configuration"] --> I["Audio Feature Dim"]
    H --> J["Motion Feature Dim"]
    H --> K["Sequence Length"]
    
    I --> B
    J --> B
    K --> B
```

**Audio Processing System Integration**

The audio processing pipeline serves as a critical bridge between raw audio input and the motion generation system, enabling the creation of realistic talking head animations driven by speech content.

Sources: [core/atomic_components/audio2motion.py:1-10](), [core/aux_models/modules/hubert_stream.py:1-22]()

---

# Page: Motion Generation

# Motion Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/models/modules/LMDM.py](core/models/modules/LMDM.py)
- [core/models/modules/dense_motion.py](core/models/modules/dense_motion.py)
- [core/models/modules/lmdm_modules/model.py](core/models/modules/lmdm_modules/model.py)
- [core/models/modules/lmdm_modules/rotary_embedding_torch.py](core/models/modules/lmdm_modules/rotary_embedding_torch.py)
- [core/models/modules/lmdm_modules/utils.py](core/models/modules/lmdm_modules/utils.py)

</details>



Motion Generation is the core component responsible for converting audio features into realistic facial motion sequences using a latent diffusion model. This system bridges the gap between audio processing and image synthesis by generating temporally coherent motion representations that drive realistic talking head animations.

For information about how audio is processed before motion generation, see [Audio Processing](#4.2). For details on how the generated motion is used to synthesize final images, see [Image Synthesis](#4.5).

## Motion Generation Pipeline

The motion generation system operates through two primary components: the Latent Motion Diffusion Model (LMDM) for generating motion from audio features, and the Dense Motion Network for converting sparse motion representations into dense motion fields.

```mermaid
graph TB
    subgraph "Input"
        AUDIO["Audio Features<br/>(HuBERT + extras)"]
        COND_FRAME["Conditioning Frame<br/>(Previous motion/keypoints)"]
    end
    
    subgraph "LMDM_Module" ["LMDM (Latent Motion Diffusion Model)"]
        NOISE["Random Noise<br/>(Gaussian)"]
        DECODER["MotionDecoder<br/>(Transformer)"]
        DIFFUSION["Diffusion Process<br/>(DDIM Sampling)"]
    end
    
    subgraph "Dense_Motion" ["Dense Motion Network"]
        DMN["DenseMotionNetwork<br/>(Hourglass)"]
        SPARSE["Sparse Motion<br/>(Keypoint-based)"]
        DENSE["Dense Motion Field<br/>(3D Deformation)"]
    end
    
    AUDIO --> LMDM_Module
    COND_FRAME --> LMDM_Module
    NOISE --> DIFFUSION
    DIFFUSION --> DECODER
    DECODER --> SPARSE
    SPARSE --> DMN
    DMN --> DENSE
```

Sources: [core/models/modules/LMDM.py:1-155](), [core/models/modules/dense_motion.py:1-105]()

## LMDM (Latent Motion Diffusion Model)

The `LMDM` class is the primary component for generating motion sequences from audio features. It implements a diffusion-based approach that learns to generate realistic facial motion by denoising from random noise conditioned on audio features.

### Key Configuration Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `motion_feat_dim` | 265 | Dimensionality of motion features |
| `audio_feat_dim` | 1024+35 | Audio feature dimension (HuBERT + extras) |
| `seq_frames` | 80 | Number of frames in sequence |
| `n_timestep` | 1000 | Number of diffusion timesteps |
| `guidance_weight` | 2 | Classifier-free guidance weight |

```mermaid
graph LR
    subgraph "LMDM_Components" ["LMDM Components"]
        MODEL["MotionDecoder<br/>(Transformer)"]
        DIFF_PARAMS["Diffusion Parameters<br/>(alphas_cumprod, betas)"]
        SAMPLING["Sampling Logic<br/>(DDIM)"]
    end
    
    subgraph "Methods" ["Key Methods"]
        PREDICT["model_predictions()"]
        SAMPLE["ddim_sample()"]
        SETUP["setup()"]
    end
    
    MODEL --> PREDICT
    DIFF_PARAMS --> PREDICT
    SAMPLING --> SAMPLE
    SETUP --> SAMPLE
```

The diffusion process uses a cosine noise schedule and implements DDIM sampling for efficient generation. The model supports classifier-free guidance for improved quality.

Sources: [core/models/modules/LMDM.py:8-88](), [core/models/modules/LMDM.py:89-155]()

## Motion Decoder Architecture

The `MotionDecoder` implements a transformer-based architecture with Feature-wise Linear Modulation (FiLM) for time-conditioned generation. It processes audio features and previous motion states to generate new motion sequences.

```mermaid
graph TB
    subgraph "Input_Processing" ["Input Processing"]
        INPUT_PROJ["input_projection<br/>(Linear)"]
        POS_ENC["Positional Encoding<br/>(Rotary/Absolute)"]
    end
    
    subgraph "Conditioning" ["Conditioning System"]
        COND_PROJ["cond_projection<br/>(Audio → Latent)"]
        TIME_MLP["time_mlp<br/>(Sinusoidal)"]
        COND_ENC["cond_encoder<br/>(TransformerEncoder)"]
    end
    
    subgraph "Decoder_Stack" ["Decoder Stack"]
        FILM_LAYER["FiLMTransformerDecoderLayer"]
        SELF_ATTN["Self Attention"]
        CROSS_ATTN["Cross Attention"]
        FILM_MOD["FiLM Modulation"]
        FF["Feed Forward"]
    end
    
    subgraph "Output" ["Output"]
        FINAL["final_layer<br/>(Linear)"]
        MOTION["Motion Sequence<br/>(265-dim × 80 frames)"]
    end
    
    INPUT_PROJ --> POS_ENC
    COND_PROJ --> COND_ENC
    TIME_MLP --> FILM_MOD
    
    POS_ENC --> SELF_ATTN
    COND_ENC --> CROSS_ATTN
    SELF_ATTN --> FILM_MOD
    CROSS_ATTN --> FILM_MOD
    FILM_MOD --> FF
    FF --> FINAL
    FINAL --> MOTION
```

The decoder uses 8 layers of `FiLMTransformerDecoderLayer` with 8 attention heads and 1024 feed-forward dimensions. Each layer applies FiLM conditioning based on diffusion timesteps.

Sources: [core/models/modules/lmdm_modules/model.py:236-398](), [core/models/modules/lmdm_modules/model.py:106-223]()

## Dense Motion Network

The `DenseMotionNetwork` converts sparse keypoint motion into dense 3D deformation fields. It uses an hourglass architecture to predict pixel-wise motion vectors and occlusion masks.

### Architecture Components

```mermaid
graph TB
    subgraph "Input_Data" ["Input Data"]
        FEATURE["3D Feature Volume<br/>(bs, 32, 16, 64, 64)"]
        KP_DRIVE["kp_driving<br/>(Sparse keypoints)"]
        KP_SOURCE["kp_source<br/>(Source keypoints)"]
    end
    
    subgraph "Processing" ["Processing Pipeline"]
        COMPRESS["compress<br/>(Conv3D 32→4)"]
        SPARSE_MOTION["create_sparse_motions()"]
        DEFORM["create_deformed_feature()"]
        HEATMAP["create_heatmap_representations()"]
    end
    
    subgraph "Hourglass_Net" ["Hourglass Network"]
        HOURGLASS["Hourglass<br/>(3D CNN)"]
        MASK_CONV["mask<br/>(Conv3D → num_kp+1)"]
        OCCLUSION["occlusion<br/>(Conv2D → 1)"]
    end
    
    subgraph "Output" ["Output"]
        DEFORMATION["deformation<br/>(3D motion field)"]
        MASK["mask<br/>(Attention weights)"]
        OCCLUSION_MAP["occlusion_map<br/>(Visibility)"]
    end
    
    FEATURE --> COMPRESS
    KP_DRIVE --> SPARSE_MOTION
    KP_SOURCE --> SPARSE_MOTION
    COMPRESS --> DEFORM
    SPARSE_MOTION --> DEFORM
    DEFORM --> HEATMAP
    HEATMAP --> HOURGLASS
    HOURGLASS --> MASK_CONV
    HOURGLASS --> OCCLUSION
    MASK_CONV --> MASK
    MASK --> DEFORMATION
    OCCLUSION --> OCCLUSION_MAP
```

The network creates sparse motion fields by computing differences between source and driving keypoints, then uses a 3D hourglass network to predict dense motion fields and occlusion masks.

Sources: [core/models/modules/dense_motion.py:13-105]()

## Diffusion Sampling Process

The LMDM implements DDIM sampling for efficient motion generation. The sampling process iteratively denoises random noise using the learned motion decoder.

### DDIM Sampling Algorithm

```mermaid
graph TB
    subgraph "Initialization" ["Initialization"]
        SETUP["setup(sampling_timesteps)"]
        NOISE_INIT["x = torch.randn(shape)"]
        TIME_PAIRS["time_pairs<br/>(T-1, T-2, ..., 0, -1)"]
    end
    
    subgraph "Sampling_Loop" ["Sampling Loop"]
        PREDICT["model_predictions()"]
        DENOISE["Denoising Step"]
        UPDATE["x = α√x₀ + c·pred_noise + σ·noise"]
    end
    
    subgraph "Model_Prediction" ["Model Prediction"]
        GUIDED["guided_forward()"]
        UNCONDITIONAL["Unconditional prediction"]
        CONDITIONAL["Conditional prediction"]
        GUIDANCE["CFG: unc + w(cond - unc)"]
    end
    
    SETUP --> NOISE_INIT
    NOISE_INIT --> TIME_PAIRS
    TIME_PAIRS --> PREDICT
    PREDICT --> GUIDED
    GUIDED --> UNCONDITIONAL
    GUIDED --> CONDITIONAL
    UNCONDITIONAL --> GUIDANCE
    CONDITIONAL --> GUIDANCE
    GUIDANCE --> DENOISE
    DENOISE --> UPDATE
    UPDATE --> PREDICT
```

The sampling process uses classifier-free guidance with a guidance weight of 2.0 to improve generation quality. The default sampling uses 50 timesteps for efficiency.

Sources: [core/models/modules/LMDM.py:89-155](), [core/models/modules/LMDM.py:337-341]()

## Integration with Audio Features

The motion generation system integrates tightly with audio processing through the conditioning mechanism. Audio features from HuBERT are processed through the conditioning pipeline to guide motion generation.

### Audio Feature Processing

| Component | Input Dimension | Output Dimension | Purpose |
|-----------|-----------------|------------------|---------|
| `cond_projection` | 1024+35 | 512 | Project audio to latent space |
| `cond_encoder` | 512 | 512 | Encode audio sequence |
| `non_attn_cond_projection` | 512 | 512 | Non-attention conditioning |

The audio conditioning supports classifier-free guidance through dropout (`cond_drop_prob`) and uses null embeddings for unconditional generation.

Sources: [core/models/modules/lmdm_modules/model.py:309-315](), [core/models/modules/lmdm_modules/model.py:360-391]()

## Key Implementation Details

### Rotary Positional Encoding

The system uses rotary positional embeddings for better sequence modeling, implemented in `RotaryEmbedding`. This provides relative positional information that improves temporal coherence.

### FiLM Conditioning

Feature-wise Linear Modulation (FiLM) is used throughout the decoder to condition on diffusion timesteps. The `DenseFiLM` class applies scale and shift operations to features.

### Memory Optimization

The system includes several optimizations:
- Compressed 3D features (32→4 channels) in dense motion network
- Cached rotary embeddings for efficiency
- Batched processing for multiple sequences

Sources: [core/models/modules/lmdm_modules/rotary_embedding_torch.py:77-133](), [core/models/modules/lmdm_modules/model.py:13-33]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/models/modules/appearance_feature_extractor.py](core/models/modules/appearance_feature_extractor.py)
- [core/models/modules/convnextv2.py](core/models/modules/convnextv2.py)
- [core/models/modules/motion_extractor.py](core/models/modules/motion_extractor.py)

</details>



## Purpose and Scope

This document covers the neural network components responsible for extracting appearance and motion features from input data in the Ditto talking head synthesis system. The feature extraction stage processes source images and driving images to extract the visual and motion representations needed for video synthesis.

For information about how these features are used in the synthesis process, see [Image Synthesis](#4.5). For details about the motion generation that consumes these features, see [Motion Generation](#4.3).

## Overview

The feature extraction system consists of two primary neural network components that extract complementary information from input images:

- **Appearance Feature Extraction**: Extracts 3D appearance features from source images using `AppearanceFeatureExtractor`
- **Motion Feature Extraction**: Extracts motion parameters, poses, and keypoints from driving images using `MotionExtractor`

```mermaid
graph TD
    subgraph "Input Data"
        SI["Source Image<br/>(256x256x3)"]
        DI["Driving Image<br/>(256x256x3)"]
    end
    
    subgraph "Feature Extraction Components"
        AFE["AppearanceFeatureExtractor<br/>core.models.modules.appearance_feature_extractor"]
        ME["MotionExtractor<br/>core.models.modules.motion_extractor"]
        CNX["ConvNeXtV2<br/>core.models.modules.convnextv2"]
    end
    
    subgraph "Extracted Features"
        AF["Appearance Features<br/>(Bx32x16x64x64)"]
        MF["Motion Parameters<br/>(pitch, yaw, roll, t, exp, scale, kp)"]
    end
    
    SI --> AFE
    DI --> ME
    ME --> CNX
    AFE --> AF
    ME --> MF
    
    style AFE fill:#f9f9f9
    style ME fill:#f9f9f9
    style CNX fill:#f9f9f9
```

**Sources:** [core/models/modules/appearance_feature_extractor.py:1-75](), [core/models/modules/motion_extractor.py:1-26](), [core/models/modules/convnextv2.py:1-151]()

## Appearance Feature Extraction

The `AppearanceFeatureExtractor` processes source images to generate 3D appearance feature volumes that capture the visual characteristics needed for synthesis.

### Architecture

```mermaid
graph TD
    subgraph "AppearanceFeatureExtractor Pipeline"
        INPUT["Source Image<br/>(Bx3x256x256)"]
        FIRST["SameBlock2d<br/>first conv layer"]
        DOWN1["DownBlock2d<br/>down_blocks[0]"]
        DOWN2["DownBlock2d<br/>down_blocks[1]"]
        SECOND["Conv2d<br/>second conv layer"]
        RESHAPE["Reshape<br/>view operation"]
        RES3D["ResBlock3d<br/>resblocks_3d"]
        OUTPUT["3D Features<br/>(Bx32x16x64x64)"]
    end
    
    INPUT --> FIRST
    FIRST --> DOWN1
    DOWN1 --> DOWN2
    DOWN2 --> SECOND
    SECOND --> RESHAPE
    RESHAPE --> RES3D
    RES3D --> OUTPUT
    
    style FIRST fill:#f9f9f9
    style DOWN1 fill:#f9f9f9
    style DOWN2 fill:#f9f9f9
    style SECOND fill:#f9f9f9
    style RES3D fill:#f9f9f9
```

**Sources:** [core/models/modules/appearance_feature_extractor.py:57-69]()

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `SameBlock2d` | Initial feature extraction | `kernel_size=(3,3)`, `padding=(1,1)` |
| `DownBlock2d` | Hierarchical downsampling | 2 blocks with increasing features |
| `Conv2d` | Final 2D convolution | `kernel_size=1`, `stride=1` |
| `ResBlock3d` | 3D residual processing | 6 blocks, `kernel_size=3`, `padding=1` |

The extractor transforms input images through progressive downsampling and reshaping operations:

1. **Initial Processing**: [core/models/modules/appearance_feature_extractor.py:58]() - `SameBlock2d` processes input `Bx3x256x256` → `Bx64x256x256`
2. **Downsampling**: [core/models/modules/appearance_feature_extractor.py:60-61]() - Two `DownBlock2d` layers progressively reduce spatial dimensions
3. **Channel Expansion**: [core/models/modules/appearance_feature_extractor.py:62]() - Final convolution expands to `max_features=512` channels
4. **3D Reshaping**: [core/models/modules/appearance_feature_extractor.py:65-67]() - Reshape to `(bs, reshape_channel, reshape_depth, h, w)`
5. **3D Processing**: [core/models/modules/appearance_feature_extractor.py:68]() - Six `ResBlock3d` layers process 3D features

**Sources:** [core/models/modules/appearance_feature_extractor.py:32-69]()

## Motion Feature Extraction

The `MotionExtractor` analyzes driving images to extract motion parameters including poses, expressions, and keypoints using a ConvNeXtV2 backbone.

### Architecture

```mermaid
graph TD
    subgraph "MotionExtractor"
        INPUT["Driving Image<br/>(Bx3x256x256)"]
        DETECTOR["convnextv2_tiny<br/>detector backbone"]
        
        subgraph "ConvNeXtV2 Output Heads"
            FC_KP["fc_kp<br/>Linear(dims[-1], 3*num_kp)"]
            FC_SCALE["fc_scale<br/>Linear(dims[-1], 1)"]
            FC_PITCH["fc_pitch<br/>Linear(dims[-1], num_bins)"]
            FC_YAW["fc_yaw<br/>Linear(dims[-1], num_bins)"]
            FC_ROLL["fc_roll<br/>Linear(dims[-1], num_bins)"]
            FC_T["fc_t<br/>Linear(dims[-1], 3)"]
            FC_EXP["fc_exp<br/>Linear(dims[-1], 3*num_kp)"]
        end
        
        subgraph "Motion Parameters"
            KP["Keypoints<br/>(3*num_kp)"]
            SCALE["Scale<br/>(1)"]
            PITCH["Pitch<br/>(num_bins)"]
            YAW["Yaw<br/>(num_bins)"]
            ROLL["Roll<br/>(num_bins)"]
            T["Translation<br/>(3)"]
            EXP["Expression<br/>(3*num_kp)"]
        end
    end
    
    INPUT --> DETECTOR
    DETECTOR --> FC_KP
    DETECTOR --> FC_SCALE
    DETECTOR --> FC_PITCH
    DETECTOR --> FC_YAW
    DETECTOR --> FC_ROLL
    DETECTOR --> FC_T
    DETECTOR --> FC_EXP
    
    FC_KP --> KP
    FC_SCALE --> SCALE
    FC_PITCH --> PITCH
    FC_YAW --> YAW
    FC_ROLL --> ROLL
    FC_T --> T
    FC_EXP --> EXP
```

**Sources:** [core/models/modules/motion_extractor.py:13-25](), [core/models/modules/convnextv2.py:96-107]()

### Motion Parameters

The `MotionExtractor` outputs seven distinct motion parameters:

| Parameter | Shape | Purpose |
|-----------|-------|---------|
| `pitch` | `(batch, num_bins)` | Head pitch rotation bins |
| `yaw` | `(batch, num_bins)` | Head yaw rotation bins |
| `roll` | `(batch, num_bins)` | Head roll rotation bins |
| `t` | `(batch, 3)` | 3D translation vector |
| `exp` | `(batch, 3*num_kp)` | Expression deformation |
| `scale` | `(batch, 1)` | Scale factor |
| `kp` | `(batch, 3*num_kp)` | Canonical keypoints |

**Sources:** [core/models/modules/convnextv2.py:122-131](), [core/models/modules/convnextv2.py:145]()

## ConvNeXtV2 Backbone

The ConvNeXtV2 architecture serves as the backbone for motion extraction, adapted specifically for predicting implicit keypoints, poses, and expression deformation.

### Network Architecture

```mermaid
graph TD
    subgraph "ConvNeXtV2 Pipeline"
        INPUT["Input Image<br/>(Bx3x256x256)"]
        
        subgraph "Downsampling Layers"
            STEM["Stem<br/>Conv2d(3→96, k=4, s=4)"]
            DOWN1["Downsample1<br/>Conv2d(96→192, k=2, s=2)"]
            DOWN2["Downsample2<br/>Conv2d(192→384, k=2, s=2)"]
            DOWN3["Downsample3<br/>Conv2d(384→768, k=2, s=2)"]
        end
        
        subgraph "Residual Stages"
            STAGE1["Stage1<br/>3x Block(96)"]
            STAGE2["Stage2<br/>3x Block(192)"]
            STAGE3["Stage3<br/>9x Block(384)"]
            STAGE4["Stage4<br/>3x Block(768)"]
        end
        
        GAP["Global Average Pooling<br/>mean([-2, -1])"]
        NORM["LayerNorm<br/>final normalization"]
        
        subgraph "Output Heads"
            HEADS["Multiple Linear Heads<br/>fc_kp, fc_scale, fc_pitch, etc."]
        end
    end
    
    INPUT --> STEM
    STEM --> STAGE1
    STAGE1 --> DOWN1
    DOWN1 --> STAGE2
    STAGE2 --> DOWN2
    DOWN2 --> STAGE3
    STAGE3 --> DOWN3
    DOWN3 --> STAGE4
    STAGE4 --> GAP
    GAP --> NORM
    NORM --> HEADS
```

**Sources:** [core/models/modules/convnextv2.py:68-107](), [core/models/modules/convnextv2.py:113-145]()

### ConvNeXtV2 Block Structure

Each ConvNeXtV2 block implements a modern residual architecture with:

1. **Depthwise Convolution**: [core/models/modules/convnextv2.py:25]() - `Conv2d(dim, dim, kernel_size=7, groups=dim)`
2. **Layer Normalization**: [core/models/modules/convnextv2.py:26]() - Channel-wise normalization
3. **MLP Expansion**: [core/models/modules/convnextv2.py:27]() - `Linear(dim, 4*dim)` expansion
4. **GELU Activation**: [core/models/modules/convnextv2.py:28]() - Gaussian Error Linear Unit
5. **Global Response Normalization**: [core/models/modules/convnextv2.py:29]() - `GRN(4*dim)`
6. **MLP Contraction**: [core/models/modules/convnextv2.py:30]() - `Linear(4*dim, dim)`
7. **Residual Connection**: [core/models/modules/convnextv2.py:44]() - `input + drop_path(x)`

**Sources:** [core/models/modules/convnextv2.py:23-45]()

## Integration with System Pipeline

The feature extraction components integrate with the broader system through standardized interfaces:

### Model Loading

Both extractors implement consistent model loading interfaces:

```python
# AppearanceFeatureExtractor
def load_model(self, ckpt_path):
    self.load_state_dict(torch.load(ckpt_path, map_location=lambda storage, loc: storage))
    self.eval()
    return self

# MotionExtractor  
def load_model(self, ckpt_path):
    self.load_state_dict(torch.load(ckpt_path, map_location=lambda storage, loc: storage))
    self.eval()
    return self
```

**Sources:** [core/models/modules/appearance_feature_extractor.py:71-74](), [core/models/modules/motion_extractor.py:22-25]()

### Configuration Parameters

| Component | Key Parameters | Default Values |
|-----------|----------------|----------------|
| `AppearanceFeatureExtractor` | `block_expansion`, `num_down_blocks`, `max_features` | `64`, `2`, `512` |
| `AppearanceFeatureExtractor` | `reshape_channel`, `reshape_depth`, `num_resblocks` | `32`, `16`, `6` |
| `MotionExtractor` | `num_kp`, `backbone` | `21`, `"convnextv2_tiny"` |
| `ConvNeXtV2` | `depths`, `dims`, `num_bins` | `[3,3,9,3]`, `[96,192,384,768]`, `66` |

**Sources:** [core/models/modules/appearance_feature_extractor.py:14-23](), [core/models/modules/motion_extractor.py:14](), [core/models/modules/convnextv2.py:96-97]()

---

# Page: Image Synthesis

# Image Synthesis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/models/modules/spade_generator.py](core/models/modules/spade_generator.py)
- [core/models/modules/stitching_network.py](core/models/modules/stitching_network.py)
- [core/models/modules/util.py](core/models/modules/util.py)
- [core/models/modules/warping_network.py](core/models/modules/warping_network.py)
- [core/models/stitch_network.py](core/models/stitch_network.py)
- [core/models/warp_network.py](core/models/warp_network.py)

</details>



This document describes the image synthesis components of the Ditto talking head synthesis pipeline. These components transform the extracted features and generated motion into the final synthesized talking head images through warping, decoding, and stitching operations. The image synthesis stage operates between feature extraction and final video output.

## 1. System Overview

The image synthesis subsystem consists of three main components:

1. **WarpNetwork**: Warps 3D features according to driving motion using dense motion fields
2. **SPADEDecoder**: Generates RGB images from warped features using SPADE normalization
3. **StitchNetwork**: Performs final stitching to blend synthesized results back to original image space

```mermaid
flowchart LR
    subgraph "Previous Pipeline Stages"
        Features["3D Features"] 
        KPSource["Source Keypoints"]
        KPDriving["Driving Keypoints"]
    end
    
    subgraph "Image Synthesis"
        Features -->|"feature_3d"| WarpNetwork["WarpNetwork"]
        KPSource -->|"kp_source"| WarpNetwork
        KPDriving -->|"kp_driving"| WarpNetwork
        WarpNetwork -->|"Warped Features"| SPADEDecoder["SPADEDecoder"]
        SPADEDecoder -->|"Generated Image"| StitchNetwork["StitchNetwork"]
        KPSource --> StitchNetwork
        KPDriving --> StitchNetwork
        StitchNetwork -->|"Final Result"| OutputImage["Synthesized Image"]
    end
```

Sources: [core/models/warp_network.py](), [core/models/modules/spade_generator.py](), [core/models/stitch_network.py]()

## 2. Feature Warping Process

The `WarpNetwork` component transforms 3D appearance features according to driving motion using dense motion fields and occlusion maps.

### 2.1 WarpNetwork Component

`WarpNetwork` serves as a high-level wrapper around the `WarpingNetwork` module, handling model loading and multi-format support (PyTorch, ONNX, TensorRT).

```mermaid
classDiagram
    class WarpNetwork {
        +model
        +model_type
        +device
        +__init__(model_path, device)
        +__call__(feature_3d, kp_source, kp_driving)
    }
    
    class WarpingNetwork {
        +DenseMotionNetwork dense_motion_network
        +forward(feature_3d, kp_source, kp_driving)
        +deform_input(inp, deformation)
    }
    
    WarpNetwork --> WarpingNetwork: loads
```

Sources: [core/models/warp_network.py:6-35](), [core/models/modules/warping_network.py:14-82]()

The `WarpNetwork` class handles:
- Model loading from different formats (ONNX, TensorRT, PyTorch)
- Input/output tensor management
- Device placement and memory optimization

### 2.2 Dense Motion Warping

The underlying `WarpingNetwork` uses a `DenseMotionNetwork` to generate dense motion fields and occlusion maps:

```mermaid
flowchart TD
    subgraph "WarpingNetwork Process"
        Feature3D["3D Features (32x16x64x64)"] --> DenseMotionNetwork["DenseMotionNetwork"]
        KPSource["Source Keypoints (21x3)"] --> DenseMotionNetwork
        KPDriving["Driving Keypoints (21x3)"] --> DenseMotionNetwork
        DenseMotionNetwork -->|"Deformation Field"| GridSample["F.grid_sample"]
        DenseMotionNetwork -->|"Occlusion Map"| OcclusionMask["Apply Occlusion"]
        Feature3D --> GridSample
        GridSample --> Reshape["Reshape to 2D"]
        Reshape --> Conv2D["Conv2D Layers"]
        Conv2D --> OcclusionMask
        OcclusionMask --> WarpedFeatures["Warped Features"]
    end
```

Sources: [core/models/modules/warping_network.py:53-82]()

The warping process:
1. Generates dense motion fields and occlusion maps from keypoints
2. Uses `F.grid_sample` to warp the 3D feature volume
3. Reshapes from 3D to 2D feature maps
4. Applies convolutional layers for feature refinement
5. Applies occlusion masking for realistic results

## 3. Image Generation Process

The image generation process uses SPADE (Spatially-Adaptive Normalization) to synthesize realistic RGB images from the warped features.

### 3.1 SPADEDecoder Component

The `SPADEDecoder` transforms warped feature maps into RGB images using a series of SPADE ResNet blocks with progressive upsampling.

```mermaid
flowchart TD
    subgraph "SPADEDecoder Process"
        WarpedFeatures["Warped Features (256x64x64)"] --> FC["Conv2d fc layer"]
        FC -->|"512x64x64"| Middle0["SPADE ResNet Block 0"]
        Middle0 --> Middle1["SPADE ResNet Block 1"]
        Middle1 --> Middle2["SPADE ResNet Block 2"]
        Middle2 --> Middle3["SPADE ResNet Block 3"]
        Middle3 --> Middle4["SPADE ResNet Block 4"]
        Middle4 --> Middle5["SPADE ResNet Block 5"]
        Middle5 --> Upsample1["Upsample 2x"]
        Upsample1 --> Up0["SPADE ResNet Up 0"]
        Up0 --> Upsample2["Upsample 2x"]
        Upsample2 --> Up1["SPADE ResNet Up 1"]
        Up1 --> ConvImg["Conv2d + PixelShuffle"]
        ConvImg --> Sigmoid["Sigmoid Activation"]
        Sigmoid --> RGBImage["RGB Image"]
    end
```

Sources: [core/models/modules/spade_generator.py:13-82]()

### 3.2 SPADE Normalization

The `SPADEDecoder` uses SPADE (Spatially-Adaptive Normalization) ResNet blocks that adapt normalization parameters spatially based on the input features:

```mermaid
classDiagram
    class SPADEDecoder {
        +Conv2d fc
        +SPADEResnetBlock G_middle_0
        +SPADEResnetBlock G_middle_1
        +SPADEResnetBlock up_0
        +SPADEResnetBlock up_1
        +Sequential conv_img
        +forward(feature)
    }
    
    class SPADEResnetBlock {
        +Conv2d conv_0
        +Conv2d conv_1
        +SPADE norm_0
        +SPADE norm_1
        +forward(x, seg)
    }
    
    class SPADE {
        +InstanceNorm2d param_free_norm
        +Sequential mlp_shared
        +Conv2d mlp_gamma
        +Conv2d mlp_beta
        +forward(x, segmap)
    }
    
    SPADEDecoder --> SPADEResnetBlock: uses
    SPADEResnetBlock --> SPADE: uses
```

Sources: [core/models/modules/spade_generator.py:13-82](), [core/models/modules/util.py:255-317]()

The SPADE normalization process:
1. Applies instance normalization to input features
2. Uses feature maps as segmentation input to generate spatial adaptation parameters
3. Applies learned gamma and beta parameters spatially to modulate the normalized features
4. This allows the network to preserve spatial structure while generating realistic textures

## 4. Stitching Process

The stitching process performs final adjustments to blend the synthesized results back into the original image space using learned transformations.

### 4.1 StitchNetwork Component

The `StitchNetwork` serves as a wrapper around the `StitchingNetwork` module, handling model loading and multi-format inference.

```mermaid
classDiagram
    class StitchNetwork {
        +model
        +model_type
        +device
        +__init__(model_path, device)
        +__call__(kp_source, kp_driving)
    }
    
    class StitchingNetwork {
        +Sequential mlp
        +stitching(kp_source, kp_driving)
        +forward(kp_source, kp_driving)
    }
    
    StitchNetwork --> StitchingNetwork: loads
```

Sources: [core/models/stitch_network.py:6-30](), [core/models/modules/stitching_network.py:27-65]()

### 4.2 Stitching Algorithm

The `StitchingNetwork` uses a multi-layer perceptron to predict adjustments for keypoint positions:

```mermaid
flowchart TD
    subgraph "StitchingNetwork Process"
        KPSource["Source Keypoints (21x3)"] --> Flatten["Flatten to 1D"]
        KPDriving["Driving Keypoints (21x3)"] --> Flatten2["Flatten to 1D"]
        Flatten --> Concat["Concatenate"]
        Flatten2 --> Concat
        Concat -->|"126 dims"| MLP["MLP (128→128→64→65)"]
        MLP --> Split["Split Delta"]
        Split -->|"63 dims"| DeltaExp["Delta Expression"]
        Split -->|"2 dims"| DeltaTxTy["Delta Translation"]
        DeltaExp --> AddExp["Add to Driving KP"]
        DeltaTxTy --> AddTrans["Add Translation"]
        AddExp --> FinalKP["Final Keypoints"]
        AddTrans --> FinalKP
    end
```

Sources: [core/models/modules/stitching_network.py:49-64]()

The stitching process:
1. Flattens source and driving keypoints into 1D vectors
2. Concatenates them as input to MLP (126 dimensions total)
3. Predicts delta adjustments for expression (63 dims) and translation (2 dims)
4. Applies deltas to driving keypoints to produce final stitched result

## 5. Component Interface

The image synthesis components have well-defined interfaces for pipeline integration:

| Component | Input Parameters | Output | Shape |
|-----------|------------------|--------|-------|
| `WarpNetwork` | `feature_3d`, `kp_source`, `kp_driving` | Warped features | (1, 256, 64, 64) |
| `SPADEDecoder` | `feature` (warped features) | RGB image | (1, 3, H, W) |
| `StitchNetwork` | `kp_source`, `kp_driving` | Adjusted keypoints | (1, 21, 3) |

Sources: [core/models/warp_network.py:14-35](), [core/models/modules/spade_generator.py:64-82](), [core/models/stitch_network.py:14-30]()

## 6. Performance Considerations

The image synthesis components support multiple model formats for optimal performance:

1. **PyTorch**: Best for development and research with full gradient computation
2. **ONNX**: Cross-platform compatibility with optimized inference
3. **TensorRT**: GPU-optimized inference for production deployment

```mermaid
flowchart LR
    subgraph "Model Format Support"
        PyTorch["PyTorch Models"] --> ONNX["ONNX Models"]
        ONNX --> TensorRT["TensorRT Engines"]
        PyTorch -.->|"Direct"| Inference["Inference Pipeline"]
        ONNX -.->|"Cross-platform"| Inference
        TensorRT -.->|"GPU Optimized"| Inference
    end
```

Sources: [core/models/warp_network.py:19-33](), [core/models/stitch_network.py:15-28]()

Each component automatically detects the model format and uses the appropriate inference path, with TensorRT providing the best performance for real-time applications.

## 6. Integration with the Full Pipeline

In the context of the full Ditto system, the decoding and rendering components represent the final stage of the processing pipeline:

```mermaid
flowchart LR
    subgraph "Earlier Pipeline Stages"
        Audio["Audio Processing"] --> Motion["Motion Generation"]
        Image["Image Processing"] --> Appearance["Appearance Extraction"]
        Motion --> WarpNetwork["Warp Network"]
        Appearance --> WarpNetwork
        WarpNetwork --> StitchNetwork["Stitch Network"]
    end
    
    subgraph "Decoding and Rendering"
        StitchNetwork -->|"Stitched Features"| DecodeF3D["DecodeF3D"]
        DecodeF3D -->|"Rendered Image"| PutBack["PutBack"]
        Image -->|"Original Frame"| PutBack
        PutBack -->|"Final Output"| Video["Output Video"]
    end
```

The decoding and rendering subsystem takes the processed features from the neural networks and transforms them into the final video output, maintaining the original background and context while replacing the facial region with the animated talking head.

Sources: [core/atomic_components/decode_f3d.py](), [core/atomic_components/putback.py]()

---

# Page: Auxiliary Models

# Auxiliary Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/aux_models/modules/__init__.py](core/aux_models/modules/__init__.py)
- [core/aux_models/modules/landmark106.py](core/aux_models/modules/landmark106.py)
- [core/aux_models/modules/landmark203.py](core/aux_models/modules/landmark203.py)
- [core/aux_models/modules/landmark478.py](core/aux_models/modules/landmark478.py)
- [core/aux_models/modules/retinaface.py](core/aux_models/modules/retinaface.py)

</details>



## Purpose and Scope

This document covers the auxiliary models that support the main talking head synthesis pipeline. These models handle preprocessing tasks including face detection, facial landmark detection, and audio feature extraction. The auxiliary models prepare input data for the core synthesis components documented in [Core Components](#4).

For information about the main synthesis pipeline that uses these auxiliary models, see [Inference Pipeline](#6). For details about audio-to-motion conversion specifically, see [Audio Processing](#4.2).

## System Overview

The auxiliary models provide essential preprocessing capabilities that extract structured information from raw inputs. Each model serves a specific role in preparing data for the main synthesis pipeline.

```mermaid
graph TD
    subgraph "Raw Inputs"
        IMG["Source Image"]
        AUDIO["Audio Input"]
    end
    
    subgraph "Auxiliary Models"
        RF["RetinaFace<br/>Face Detection"]
        LM106["Landmark106<br/>106-point landmarks"]
        LM203["Landmark203<br/>203-point landmarks"]
        LM478["Landmark478<br/>478-point landmarks"]
        HUBERT["HubertStreamingONNX<br/>Audio features"]
    end
    
    subgraph "Structured Outputs"
        BBOX["Face Bounding Boxes"]
        KPS["Keypoints"]
        LMK106["106 Landmarks"]
        LMK203["203 Landmarks"]
        LMK478["478 Landmarks"]
        AFEAT["Audio Features"]
    end
    
    subgraph "Core Pipeline"
        CORE["Core Synthesis Models"]
    end
    
    IMG --> RF
    IMG --> LM106
    IMG --> LM203
    IMG --> LM478
    AUDIO --> HUBERT
    
    RF --> BBOX
    RF --> KPS
    LM106 --> LMK106
    LM203 --> LMK203
    LM478 --> LMK478
    HUBERT --> AFEAT
    
    BBOX --> CORE
    KPS --> CORE
    LMK106 --> CORE
    LMK203 --> CORE
    LMK478 --> CORE
    AFEAT --> CORE
```

**Sources:** [core/aux_models/modules/__init__.py:1-5]()

## Face Detection with RetinaFace

The `RetinaFace` class provides face detection capabilities using ONNX runtime inference. It detects faces in images and returns bounding boxes and keypoints.

```mermaid
graph LR
    subgraph "RetinaFace Processing"
        INPUT["Input Image"]
        RESIZE["Image Resizing<br/>detect()"]
        FORWARD["ONNX Inference<br/>forward()"]
        NMS["Non-Maximum Suppression<br/>nms()"]
        OUTPUT["Bounding Boxes + Keypoints"]
    end
    
    INPUT --> RESIZE
    RESIZE --> FORWARD
    FORWARD --> NMS
    NMS --> OUTPUT
    
    subgraph "Key Methods"
        DETECT["detect(img, input_size, max_num)"]
        FORWARD_M["forward(img, threshold)"]
        NMS_M["nms(dets)"]
    end
```

### Key Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Input Size | Model input dimensions | 512x512 pixels |
| Detection Threshold | Minimum confidence score | 0.5 (configurable) |
| NMS Threshold | Non-maximum suppression | 0.4 |
| Anchor Ratios | Feature pyramid network scales | [8, 16, 32] |

The `RetinaFace` class initializes with ONNX runtime providers and processes images through several stages:

1. **Image Preprocessing**: Resizes input images while maintaining aspect ratio [core/aux_models/modules/retinaface.py:137-148]()
2. **Feature Extraction**: Runs ONNX inference to detect faces [core/aux_models/modules/retinaface.py:87-130]()
3. **Post-processing**: Applies non-maximum suppression and scoring [core/aux_models/modules/retinaface.py:186-214]()

**Sources:** [core/aux_models/modules/retinaface.py:56-216]()

## Landmark Detection Systems

The system provides three different landmark detection models with varying levels of detail, each optimized for different use cases.

```mermaid
graph TD
    subgraph "Landmark Detection Pipeline"
        FACE["Face Region"]
        
        subgraph "106-Point System"
            LM106_CLS["Landmark106"]
            LM106_PROC["transform() + trans_points2d()"]
            LM106_OUT["106 landmarks"]
        end
        
        subgraph "203-Point System"
            LM203_CLS["Landmark203"]
            LM203_PROC["run() + _transform_pts()"]
            LM203_OUT["203 landmarks"]
        end
        
        subgraph "478-Point System"
            LM478_CLS["Landmark478"]
            LM478_PROC["MediaPipe FaceLandmarker"]
            LM478_OUT["478 landmarks"]
        end
    end
    
    FACE --> LM106_CLS
    FACE --> LM203_CLS
    FACE --> LM478_CLS
    
    LM106_CLS --> LM106_PROC
    LM203_CLS --> LM203_PROC
    LM478_CLS --> LM478_PROC
    
    LM106_PROC --> LM106_OUT
    LM203_PROC --> LM203_OUT
    LM478_PROC --> LM478_OUT
```

### Landmark106

The `Landmark106` class provides 106-point facial landmark detection using ONNX runtime.

**Key Features:**
- Input size: 192x192 pixels
- ONNX-based inference with CUDA/CPU support
- Similarity transformation for coordinate mapping
- Affine transformation for result projection

The processing pipeline includes image transformation [core/aux_models/modules/landmark106.py:9-25]() and coordinate mapping [core/aux_models/modules/landmark106.py:28-36]().

### Landmark203

The `Landmark203` class provides higher-resolution 203-point landmark detection.

**Key Features:**
- Input size: 224x224 pixels
- RGB input format with normalization
- Transformation matrix support for coordinate mapping
- Direct ONNX inference with minimal preprocessing

The class processes cropped RGB images [core/aux_models/modules/landmark203.py:28-41]() and applies coordinate transformations [core/aux_models/modules/landmark203.py:5-11]().

### Landmark478

The `Landmark478` class uses MediaPipe for the most detailed 478-point landmark detection.

**Key Features:**
- MediaPipe FaceLandmarker integration
- Support for face blendshapes and transformation matrices
- Single face detection mode
- Direct numpy array and file input support

The class provides detection methods for both file paths [core/aux_models/modules/landmark478.py:18-21]() and numpy arrays [core/aux_models/modules/landmark478.py:23-26]().

**Sources:** [core/aux_models/modules/landmark106.py:40-84](), [core/aux_models/modules/landmark203.py:14-42](), [core/aux_models/modules/landmark478.py:6-36]()

## Audio Feature Extraction

The `HubertStreamingONNX` class handles audio feature extraction for the audio-to-motion pipeline, though the implementation details are not included in the provided files.

```mermaid
graph LR
    subgraph "Audio Processing"
        AUDIO_IN["Audio Input<br/>.wav files"]
        HUBERT["HubertStreamingONNX"]
        FEAT_OUT["Audio Features"]
    end
    
    subgraph "Integration"
        A2M["Audio2Motion Pipeline"]
        LMDM["LMDM Model"]
    end
    
    AUDIO_IN --> HUBERT
    HUBERT --> FEAT_OUT
    FEAT_OUT --> A2M
    A2M --> LMDM
```

The `HubertStreamingONNX` class is imported in the auxiliary models module and provides streaming audio feature extraction capabilities for real-time processing.

**Sources:** [core/aux_models/modules/__init__.py:5]()

## Model Integration Architecture

The auxiliary models integrate with the main system through standardized interfaces and shared execution contexts.

```mermaid
graph TD
    subgraph "Auxiliary Model Runtime"
        ONNX_RT["ONNXRuntime Sessions"]
        CUDA_PROV["CUDAExecutionProvider"]
        CPU_PROV["CPUExecutionProvider"]
        MP_RT["MediaPipe Runtime"]
    end
    
    subgraph "Model Instances"
        RF_INST["RetinaFace(model_file, device)"]
        LM106_INST["Landmark106(model_file, device)"]
        LM203_INST["Landmark203(model_file, device)"]
        LM478_INST["Landmark478(task_path)"]
        HUB_INST["HubertStreamingONNX(...)"]
    end
    
    subgraph "Core Pipeline Integration"
        AVATAR_REG["AvatarRegistrar"]
        AUDIO_PROC["Audio2Motion"]
        MOTION_GEN["Motion Generation"]
    end
    
    ONNX_RT --> RF_INST
    ONNX_RT --> LM106_INST
    ONNX_RT --> LM203_INST
    MP_RT --> LM478_INST
    ONNX_RT --> HUB_INST
    
    CUDA_PROV --> ONNX_RT
    CPU_PROV --> ONNX_RT
    
    RF_INST --> AVATAR_REG
    LM106_INST --> AVATAR_REG
    LM203_INST --> AVATAR_REG
    LM478_INST --> AVATAR_REG
    HUB_INST --> AUDIO_PROC
    
    AVATAR_REG --> MOTION_GEN
    AUDIO_PROC --> MOTION_GEN
```

### Runtime Configuration

All ONNX-based auxiliary models support both CUDA and CPU execution providers:

```python
# Device configuration pattern used across models
if device == "cuda":
    providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
else:
    providers = ["CPUExecutionProvider"]
```

This pattern appears in `RetinaFace` [core/aux_models/modules/retinaface.py:58-61](), `Landmark106` [core/aux_models/modules/landmark106.py:42-45](), and `Landmark203` [core/aux_models/modules/landmark203.py:16-19]().

**Sources:** [core/aux_models/modules/retinaface.py:57-67](), [core/aux_models/modules/landmark106.py:41-59](), [core/aux_models/modules/landmark203.py:15-22](), [core/aux_models/modules/landmark478.py:7-16]()

---

# Page: Inference Pipeline

# Inference Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive walkthrough of the inference pipeline that generates talking head videos from audio and source images. The pipeline orchestrates all system components to process inputs, execute neural network models, and produce final video outputs.

For information about individual components, see [Core Components](#4). For model format details, see [Model Formats](#3.2). For configuration system specifics, see [Configuration System](#3.1).

## Pipeline Overview

The inference pipeline is implemented in `inference.py` and serves as the main entry point for generating talking head videos. It coordinates the execution of multiple neural network models across different processing stages.

### High-Level Flow

```mermaid
flowchart TD
    CLI["inference.py CLI Interface"] --> CONFIG["Configuration Loading"]
    CONFIG --> MODELS["Model Loading & Initialization"]
    MODELS --> AVATAR["Avatar Registration"]
    MODELS --> AUDIO["Audio Processing"]
    AVATAR --> MOTION["Motion Generation"]
    AUDIO --> MOTION
    MOTION --> SYNTHESIS["Image Synthesis"]
    SYNTHESIS --> OUTPUT["Video Output Generation"]
    
    CONFIG --> |"*.pkl files"| MODELS
    AVATAR --> |"Face features"| SYNTHESIS
    AUDIO --> |"Audio features"| MOTION
    MOTION --> |"Motion vectors"| SYNTHESIS
```

Sources: [README.md:138-169]()

## Step-by-Step Pipeline Execution

### 1. Configuration and Model Loading

The pipeline begins by loading configuration and initializing models based on the specified format (PyTorch, ONNX, or TensorRT).

```mermaid
flowchart TB
    subgraph "Configuration Loading"
        PKL["*.pkl Configuration Files"]
        CFG_TRT["v0.4_hubert_cfg_trt.pkl"]
        CFG_ONLINE["v0.4_hubert_cfg_trt_online.pkl"]
        CFG_PYTORCH["v0.4_hubert_cfg_pytorch.pkl"]
    end
    
    subgraph "Model Initialization"
        PYTORCH["PyTorch Models (.pth)"]
        ONNX["ONNX Models (.onnx)"]
        TRT["TensorRT Engines (.engine)"]
    end
    
    subgraph "Core Components"
        APPEARANCE["AppearanceExtractor"]
        MOTION_EXT["MotionExtractor"]
        LMDM["LMDM Model"]
        WARP["WarpNetwork"]
        DECODER["Decoder"]
        STITCH["StitchNetwork"]
    end
    
    PKL --> CFG_TRT
    PKL --> CFG_ONLINE
    PKL --> CFG_PYTORCH
    
    CFG_TRT --> TRT
    CFG_ONLINE --> TRT
    CFG_PYTORCH --> PYTORCH
    
    PYTORCH --> APPEARANCE
    ONNX --> MOTION_EXT
    TRT --> LMDM
    
    APPEARANCE --> WARP
    MOTION_EXT --> DECODER
    LMDM --> STITCH
```

Sources: [README.md:100-130](), [README.md:177-198]()

### 2. Input Processing Stage

The pipeline processes both audio and source image inputs through specialized components.

```mermaid
sequenceDiagram
    participant CLI as inference.py
    participant AR as AvatarRegistrar
    participant AUDIO as Audio Processing
    participant HUBERT as HubertStreamingONNX
    participant DETECT as Face Detection Models
    
    CLI->>AR: source_path (image.png)
    CLI->>AUDIO: audio_path (audio.wav)
    
    AR->>DETECT: Face detection & landmarks
    DETECT->>DETECT: RetinaFace/BlazeFace
    DETECT->>DETECT: Landmark106/203/478
    DETECT->>AR: Face region & landmarks
    
    AUDIO->>HUBERT: Audio waveform
    HUBERT->>AUDIO: Audio features
    
    AR->>CLI: Processed face data
    AUDIO->>CLI: Audio feature sequence
```

Sources: [README.md:104-116](), [README.md:140-158]()

### 3. Motion Generation and Feature Extraction

The core neural network processing involves generating motion from audio and extracting visual features.

```mermaid
flowchart LR
    subgraph "Feature Extraction"
        AUDIO_FEAT["Audio Features"]
        SOURCE_IMG["Source Image"]
        APP_EXT["AppearanceExtractor"]
        MOT_EXT["MotionExtractor"]
    end
    
    subgraph "Motion Generation"
        LMDM_MODEL["LMDM Model"]
        MOTION_VEC["Motion Vectors"]
        DENSE_MOTION["Dense Motion Network"]
    end
    
    subgraph "Warping & Synthesis"
        WARP_NET["WarpNetwork"]
        DECODER_NET["Decoder"]
        STITCH_NET["StitchNetwork"]
    end
    
    AUDIO_FEAT --> LMDM_MODEL
    SOURCE_IMG --> APP_EXT
    SOURCE_IMG --> MOT_EXT
    
    LMDM_MODEL --> MOTION_VEC
    MOTION_VEC --> DENSE_MOTION
    
    APP_EXT --> WARP_NET
    DENSE_MOTION --> WARP_NET
    WARP_NET --> DECODER_NET
    DECODER_NET --> STITCH_NET
```

Sources: [README.md:104-129]()

### 4. Image Synthesis and Output Generation

The final stage synthesizes video frames and assembles them into the output video.

```mermaid
flowchart TD
    subgraph "Frame Generation"
        WARPED["Warped Features"]
        DECODED["Decoded Images"]
        STITCHED["Stitched Frames"]
    end
    
    subgraph "Video Assembly"
        FRAMES["Individual Frames"]
        FFMPEG["FFmpeg Processing"]
        OUTPUT["result.mp4"]
    end
    
    WARPED --> DECODED
    DECODED --> STITCHED
    STITCHED --> FRAMES
    FRAMES --> FFMPEG
    FFMPEG --> OUTPUT
    
    OUTPUT --> |"output_path"| USER["User Output"]
```

Sources: [README.md:146-158]()

## Configuration Management

The pipeline supports multiple configuration profiles for different deployment scenarios.

### Configuration Types

| Configuration File | Purpose | Model Format | Use Case |
|-------------------|---------|--------------|----------|
| `v0.4_hubert_cfg_trt.pkl` | Offline TensorRT | TensorRT | Production inference |
| `v0.4_hubert_cfg_trt_online.pkl` | Online TensorRT | TensorRT | Streaming/real-time |
| `v0.4_hubert_cfg_pytorch.pkl` | PyTorch | PyTorch | Development/research |

Sources: [README.md:132-134](), [README.md:182]()

## Model Execution Strategies

The pipeline supports three execution strategies based on model format:

### TensorRT Execution (Recommended)

```mermaid
flowchart LR
    subgraph "TensorRT Pipeline"
        TRT_ENGINES["*.engine files"]
        TRT_CONFIG["v0.4_hubert_cfg_trt.pkl"]
        GPU_EXEC["GPU Execution"]
        OPTIMIZED["Optimized Performance"]
    end
    
    TRT_CONFIG --> TRT_ENGINES
    TRT_ENGINES --> GPU_EXEC
    GPU_EXEC --> OPTIMIZED
```

**Command Example:**
```bash
python inference.py \
    --data_root "./checkpoints/ditto_trt_Ampere_Plus" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_trt.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

Sources: [README.md:151-158]()

### PyTorch Execution

```mermaid
flowchart LR
    subgraph "PyTorch Pipeline"
        PYTORCH_MODELS["*.pth files"]
        PYTORCH_CONFIG["v0.4_hubert_cfg_pytorch.pkl"]
        DEV_EXEC["Development Execution"]
        FLEXIBLE["Flexible & Debuggable"]
    end
    
    PYTORCH_CONFIG --> PYTORCH_MODELS
    PYTORCH_MODELS --> DEV_EXEC
    DEV_EXEC --> FLEXIBLE
```

**Command Example:**
```bash
python inference.py \
    --data_root "./checkpoints/ditto_pytorch" \
    --cfg_pkl "./checkpoints/ditto_cfg/v0.4_hubert_cfg_pytorch.pkl" \
    --audio_path "./example/audio.wav" \
    --source_path "./example/image.png" \
    --output_path "./tmp/result.mp4"
```

Sources: [README.md:202-209]()

## Error Handling and Optimization

### GPU Compatibility

The pipeline includes automatic fallback mechanisms for GPU compatibility issues:

```mermaid
flowchart TD
    TRT_AMPERE["TensorRT Ampere+ Models"]
    COMPAT_CHECK["GPU Compatibility Check"]
    CONVERT["cvt_onnx_to_trt.py"]
    CUSTOM_TRT["Custom TensorRT Models"]
    FALLBACK["ONNX Fallback"]
    
    TRT_AMPERE --> COMPAT_CHECK
    COMPAT_CHECK --> |"Compatible"| EXECUTE["Execute Pipeline"]
    COMPAT_CHECK --> |"Incompatible"| CONVERT
    CONVERT --> CUSTOM_TRT
    CUSTOM_TRT --> EXECUTE
    CONVERT --> |"Conversion fails"| FALLBACK
    FALLBACK --> EXECUTE
```

**Conversion Command:**
```bash
python scripts/cvt_onnx_to_trt.py \
    --onnx_dir "./checkpoints/ditto_onnx" \
    --trt_dir "./checkpoints/ditto_trt_custom"
```

Sources: [README.md:160-168]()

### Performance Considerations

The pipeline implements several optimization strategies:

- **Model Format Selection**: TensorRT for production, PyTorch for development
- **Precision Settings**: FP16 for most models, FP32 for critical components
- **Batch Processing**: Efficient frame-by-frame processing
- **Memory Management**: Automatic GPU memory optimization

Sources: [README.md:117-129]()

## Input/Output Specifications

### Supported Input Formats

| Input Type | Format | Requirements |
|------------|--------|--------------|
| Audio | `.wav` | Sample rate: 16kHz recommended |
| Source Image | `.png` | Face clearly visible, high resolution |
| Configuration | `.pkl` | Matching model format |

### Output Format

- **Video**: `.mp4` format with H.264 encoding
- **Frame Rate**: Configurable, typically 25 FPS
- **Resolution**: Depends on source image resolution

Sources: [README.md:143-146]()

---

# Page: Legal Information

# Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document specifies the licensing terms and conditions for the Ditto Talking Head synthesis system. The system is distributed under the Apache License, Version 2.0.

## License Overview

The Ditto Talking Head synthesis system is licensed under the Apache License, Version 2.0, effective January 2004. This license applies to all source code, configuration files, and documentation in the repository.

### License Coverage

```mermaid
flowchart TD
    subgraph "Licensed Components"
        inference_py["inference.py"]
        cvt_script["cvt_onnx_to_trt.py"]
        avatar_registrar["AvatarRegistrar"]
        audio2motion["Audio2Motion"]
        config_files["Configuration (.pkl files)"]
    end
    
    license["Apache License 2.0"]
    
    inference_py --> license
    cvt_script --> license
    avatar_registrar --> license
    audio2motion --> license
    config_files --> license
    
    license --> section2["Section 2: Copyright Grant"]
    license --> section3["Section 3: Patent Grant"]
    license --> section4["Section 4: Redistribution"]
    license --> section7["Section 7: Warranty Disclaimer"]
    license --> section8["Section 8: Liability Limitation"]
```

Sources: [LICENSE:1-201]()

## License Terms

### Rights Granted

The Apache License 2.0 grants the following rights:

| Right | License Section | Description |
|-------|----------------|-------------|
| Copyright License | Section 2 | Perpetual, worldwide, non-exclusive, royalty-free copyright license to reproduce, prepare derivative works, publicly display, publicly perform, sublicense, and distribute |
| Patent License | Section 3 | Perpetual, worldwide, non-exclusive, royalty-free patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer |

### Redistribution Conditions

Section 4 requires compliance with the following conditions when redistributing:

1. **License Copy**: Provide a copy of this License to recipients
2. **Attribution**: Retain all copyright, patent, trademark, and attribution notices from the Source form
3. **Modification Notice**: Cause modified files to carry prominent notices stating the changes
4. **NOTICE File**: If the Work includes a NOTICE text file, include readable copy of attribution notices in derivative works

Sources: [LICENSE:66-128]()

## Distribution Requirements

### Redistribution Workflow

```mermaid
flowchart TD
    distribute["Distribute Ditto System"]
    
    distribute --> check_source{"Source or Object form?"}
    
    check_source -->|"Source"| source_reqs["Requirements:
    - Include LICENSE file
    - Retain copyright notices
    - Mark modified files"]
    
    check_source -->|"Object"| object_reqs["Requirements:
    - Include LICENSE file
    - Provide attribution notices
    - Include NOTICE file contents"]
    
    source_reqs --> modifications{"Made modifications?"}
    object_reqs --> modifications
    
    modifications -->|"Yes"| modified["Additional Requirements:
    - Mark changed files (Section 4b)
    - State changes made"]
    
    modifications -->|"No"| compliant["Distribution Compliant"]
    modified --> compliant
```

Sources: [LICENSE:89-128]()

## Third-Party Dependencies

The Ditto system uses external model files and dependencies that may have separate licenses:

### Model Files

Pre-trained models referenced in the system may have independent licensing:

| Model Type | File Extensions | License Status |
|------------|----------------|----------------|
| PyTorch Models | `.pth`, `.pt`, `.pth.tar` | Check individual model licenses |
| ONNX Models | `.onnx` | Check individual model licenses |
| Configuration | `.pkl` files | Covered by Apache 2.0 |

### Component Dependencies

```mermaid
graph TD
    ditto_system["Ditto System (Apache 2.0)"]
    
    ditto_system --> pytorch_models["PyTorch Models (.pth)"]
    ditto_system --> onnx_models["ONNX Models (.onnx)"]
    ditto_system --> config_files["Config Files (.pkl)"]
    
    pytorch_models --> separate_license["May have separate licenses"]
    onnx_models --> separate_license
    config_files --> apache_license["Apache 2.0"]
    
    separate_license --> verify["Verify licensing before use"]
```

Sources: [LICENSE:1-201]()

## Warranty and Liability

### Warranty Disclaimer (Section 7)

The software is provided on an "AS IS" basis, without warranties or conditions of any kind, including:

- No warranty of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE
- Users are solely responsible for determining appropriateness of use
- Users assume all risks associated with exercising permissions under the license

### Liability Limitation (Section 8)

Contributors shall not be liable for damages including:
- Direct, indirect, special, incidental, or consequential damages
- Damages for loss of goodwill, work stoppage, computer failure or malfunction
- Any and all other commercial damages or losses

Sources: [LICENSE:143-163]()

## Patent License (Section 3)

The Apache License 2.0 includes patent protection:

### Patent Grant
Each Contributor grants a perpetual, worldwide, non-exclusive, royalty-free patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer the Work.

### Patent Termination
Patent licenses granted under this License terminate if you institute patent litigation against any entity alleging that the Work constitutes direct or contributory patent infringement.

### License Relationship to Code Components

```mermaid
classDiagram
    class ApacheLicense2_0 {
        +section2_copyright_license()
        +section3_patent_license()
        +section4_redistribution()
        +section7_warranty_disclaimer()
        +section8_liability_limitation()
    }
    
    class inference_py {
        +main()
        +run_inference()
    }
    
    class cvt_onnx_to_trt_py {
        +convert_models()
    }
    
    class AvatarRegistrar {
        +register_avatar()
    }
    
    class Audio2Motion {
        +audio_to_motion()
    }
    
    ApacheLicense2_0 ||--|| inference_py : "governs"
    ApacheLicense2_0 ||--|| cvt_onnx_to_trt_py : "governs"
    ApacheLicense2_0 ||--|| AvatarRegistrar : "governs"
    ApacheLicense2_0 ||--|| Audio2Motion : "governs"
```

Sources: [LICENSE:73-87]()

## Patent Considerations

The Apache License 2.0 includes a patent license from contributors. This means:

1. Contributors grant you a patent license for their contributions
2. If you initiate patent litigation against any entity alleging that the work infringes a patent, your rights under the license will terminate

This provision helps protect the community from patent litigation while allowing commercial use of the software.

Sources: [LICENSE:73-87]()

## Proper Attribution

When using the Ditto Talking Head system in published work, it is good practice to cite the original work. While the specific citation format is not mandated by the license, including proper attribution helps acknowledge the original creators and complies with the license requirements.

## Conclusion

The Ditto Talking Head system is released under the Apache License 2.0, a permissive license that allows for broad use, modification, and distribution while requiring proper attribution and notification of changes. When using this system, ensure you comply with all license terms, particularly if you distribute modified versions or incorporate it into commercial products.

For specific legal advice related to your use case, consult with a legal professional familiar with open-source licensing.