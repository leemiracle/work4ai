<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 2 Getting Started · fetched 2026-11-22 -->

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

