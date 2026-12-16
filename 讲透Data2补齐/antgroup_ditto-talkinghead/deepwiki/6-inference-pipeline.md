<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/ditto-talkinghead · page 6 Inference Pipeline · fetched 2026-11-22 -->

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

