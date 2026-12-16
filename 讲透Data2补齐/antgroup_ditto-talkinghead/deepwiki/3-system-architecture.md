<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 3 System Architecture · fetched 2026-11-22 -->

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

