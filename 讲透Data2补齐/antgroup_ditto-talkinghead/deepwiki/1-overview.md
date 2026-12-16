<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 1 Overview · fetched 2026-11-22 -->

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

