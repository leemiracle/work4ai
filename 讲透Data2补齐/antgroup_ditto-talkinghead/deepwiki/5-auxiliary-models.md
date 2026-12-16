<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 5 Auxiliary Models · fetched 2026-11-22 -->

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

