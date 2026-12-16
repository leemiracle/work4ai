<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 10 Dependencies and External Integrations · fetched 2026-11-19 -->

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive documentation of all Python package dependencies required by the Wan2.2 video generation system. Dependencies are organized into three categories: base system requirements, S2V-specific requirements, and animation-specific requirements. For information about installation procedures, see [Installation](#3.1). For details on external tool integrations, see [External Integrations](#10).

## Overview

The Wan2.2 system uses a modular dependency structure where core functionality requires a base set of packages, while specialized tasks (S2V and Animation) have additional requirements. This design allows users to install only the dependencies needed for their specific use case, minimizing installation complexity and storage requirements.

```mermaid
graph TB
    subgraph "Base System"
        BaseReq["requirements.txt<br/>16 core packages"]
    end
    
    subgraph "Task-Specific Extensions"
        S2VReq["requirements_s2v.txt<br/>19 additional packages<br/>for Speech-to-Video"]
        AnimateReq["requirements_animate.txt<br/>8 additional packages<br/>for Animation"]
    end
    
    subgraph "Supported Tasks"
        T2V["T2V-A14B<br/>Text-to-Video"]
        I2V["I2V-A14B<br/>Image-to-Video"]
        TI2V["TI2V-5B<br/>Text+Image-to-Video"]
        S2V["S2V-14B<br/>Speech-to-Video"]
        Animate["Animate-14B<br/>Character Animation"]
    end
    
    BaseReq --> T2V
    BaseReq --> I2V
    BaseReq --> TI2V
    
    BaseReq --> S2V
    S2VReq --> S2V
    
    BaseReq --> Animate
    AnimateReq --> Animate
    
    style BaseReq fill:#f9f9f9
    style S2VReq fill:#f9f9f9
    style AnimateReq fill:#f9f9f9
```

**Diagram: Dependency Hierarchy and Task Requirements**

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Base System Dependencies

The base system dependencies defined in `requirements.txt` provide the core functionality for T2V, I2V, and TI2V generation tasks. These packages support the diffusion models, VAE, text encoding, and basic video I/O operations.

### Core Framework Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `torch` | >=2.4.0 | PyTorch deep learning framework, provides tensor operations and GPU acceleration |
| `torchvision` | >=0.19.0 | Vision utilities for image/video processing and transforms |
| `torchaudio` | (latest) | Audio processing utilities, required for S2V integration |
| `transformers` | >=4.49.0,<=4.51.3 | Hugging Face library for T5 text encoder (`umt5-xxl`) |
| `tokenizers` | >=0.20.3 | Fast tokenization for text processing |
| `accelerate` | >=1.1.1 | Hugging Face library for distributed training/inference utilities |
| `diffusers` | >=0.31.0 | Diffusion model schedulers (UniPC, DPM++) and utilities |

The version constraint on `transformers` (<=4.51.3) prevents compatibility issues with newer releases that may introduce breaking changes to the T5 model API.

Sources: [requirements.txt:1-8]()

### Video and Image Processing

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `opencv-python` | >=4.9.0.80 | Video frame manipulation, resizing, and color space conversions |
| `imageio` | [ffmpeg] | Video I/O with FFmpeg backend for encoding/decoding |
| `imageio-ffmpeg` | (latest) | FFmpeg binaries bundled with imageio |
| `numpy` | >=1.23.5,<2 | Numerical array operations, constrained to <2 to avoid breaking changes |

The `numpy` version is constrained to `<2` to maintain compatibility with existing code that may rely on NumPy 1.x behavior. The `imageio[ffmpeg]` syntax installs imageio with FFmpeg support enabled.

Sources: [requirements.txt:4,10,14,16]()

### Optimization and Utilities

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `flash_attn` | (latest) | FlashAttention kernels for memory-efficient attention computation |
| `tqdm` | (latest) | Progress bars for generation steps |
| `easydict` | (latest) | Dictionary-based configuration management |
| `ftfy` | (latest) | Text encoding/decoding fixes for Unicode handling |
| `dashscope` | (latest) | Alibaba Cloud API client for prompt extension with Qwen models |

The `flash_attn` package provides significant performance improvements on compatible GPUs (Ampere, Ada, Hopper architectures) and is particularly important for FlashAttention3 support on Hopper GPUs.

Sources: [requirements.txt:9,11-13,15]()

```mermaid
graph LR
    subgraph "Core Inference Flow"
        Input["Input:<br/>Text/Image"]
        Transform["transformers<br/>T5 encoding"]
        Diff["diffusers<br/>Scheduler"]
        Model["torch<br/>DiT forward"]
        Flash["flash_attn<br/>Attention kernels"]
        Decode["torchvision<br/>VAE decode"]
        Output["opencv-python<br/>imageio<br/>Video write"]
    end
    
    Input --> Transform
    Transform --> Model
    Model --> Flash
    Model --> Diff
    Diff --> Model
    Flash --> Model
    Model --> Decode
    Decode --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Base Dependency Usage in Inference Pipeline**

Sources: [requirements.txt]()

## S2V-Specific Dependencies

The S2V task requires additional dependencies for audio processing, text-to-speech synthesis, and speech recognition. These are defined in `requirements_s2v.txt` and must be installed alongside base dependencies for S2V functionality.

### Audio Processing and Speech Recognition

| Package | Purpose |
|---------|---------|
| `openai-whisper` | Automatic speech recognition (ASR) for processing input audio |
| `librosa` | Audio analysis and feature extraction |
| `pyworld` | Vocoder for speech synthesis and manipulation |
| `decord` | Efficient video decoding with audio stream support |

The `decord` package appears in both S2V and animation requirements as it provides efficient video/audio decoding capabilities used by multiple tasks.

Sources: [requirements_s2v.txt:1,16-17]()

### Configuration and Model Management

| Package | Purpose |
|---------|---------|
| `HyperPyYAML` | YAML-based configuration parsing for CosyVoice TTS |
| `omegaconf` | Hierarchical configuration management |
| `hydra-core` | Configuration composition framework |
| `conformer` | Conformer neural network architecture for audio models |
| `lightning` | PyTorch Lightning framework for training infrastructure |

These packages support the CosyVoice TTS integration, which uses Hydra/OmegaConf for configuration and PyTorch Lightning for model implementation.

Sources: [requirements_s2v.txt:2,6-9]()

### Model Inference and Utilities

| Package | Purpose |
|---------|---------|
| `onnxruntime` | ONNX Runtime for optimized inference of audio encoder models |
| `inflect` | English language inflection for text normalization |
| `wetext` | Text normalization utilities for TTS preprocessing |
| `modelscope` | ModelScope platform integration for downloading CosyVoice models |
| `GitPython` | Git integration for model repository management |

The `onnxruntime` package enables efficient inference of the `wav2vec2` audio encoder used in S2V processing.

Sources: [requirements_s2v.txt:3-5,18-19]()

### Data Processing and Visualization

| Package | Purpose |
|---------|---------|
| `rich` | Rich terminal output for enhanced logging |
| `gdown` | Google Drive file downloader for model weights |
| `wget` | HTTP file downloader utility |
| `matplotlib` | Plotting library for visualization during development |
| `pyarrow` | Apache Arrow data format support |

Sources: [requirements_s2v.txt:10-14]()

```mermaid
graph TB
    subgraph "S2V Pipeline Dependencies"
        AudioIn["Input Audio"]
        
        TTSCheck{"TTS enabled?"}
        WeText["wetext<br/>inflect<br/>Text normalization"]
        CosyVoice["CosyVoice TTS<br/>HyperPyYAML<br/>omegaconf<br/>hydra-core"]
        
        AudioProc["librosa<br/>pyworld<br/>Audio processing"]
        AudioEnc["wav2vec2<br/>onnxruntime<br/>Audio encoding"]
        
        WhisperCheck{"Need ASR?"}
        Whisper["openai-whisper<br/>Speech recognition"]
        
        WanS2V["WanS2V model"]
    end
    
    AudioIn --> TTSCheck
    TTSCheck -->|"Yes"| WeText
    WeText --> CosyVoice
    CosyVoice --> AudioProc
    
    TTSCheck -->|"No"| AudioProc
    AudioProc --> AudioEnc
    AudioEnc --> WanS2V
    
    AudioIn --> WhisperCheck
    WhisperCheck -->|"Yes"| Whisper
    
    style AudioIn fill:#f9f9f9
    style WanS2V fill:#f9f9f9
```

**Diagram: S2V Dependency Usage in Audio Processing**

Sources: [requirements_s2v.txt]()

## Animation-Specific Dependencies

The animation and character replacement tasks require dependencies for face processing, segmentation, and model fine-tuning. These are defined in `requirements_animate.txt`.

### Face Processing and Segmentation

| Package | Version/Source | Purpose |
|---------|----------------|---------|
| `SAM-2` | git+https://github.com/facebookresearch/sam2.git@0e78a11 | Segment Anything Model 2 for video segmentation and mask generation |
| `onnxruntime` | (latest) | ONNX Runtime for face detection and landmark models |

The SAM-2 dependency is installed directly from the Facebook Research GitHub repository at a specific commit (`0e78a11...`) to ensure compatibility. This is specified using pip's editable git install syntax.

Sources: [requirements_animate.txt:3,6]()

### Model Adaptation

| Package | Purpose |
|---------|---------|
| `peft` | Parameter-Efficient Fine-Tuning library for LoRA and adapter modules |
| `sentencepiece` | Tokenization for multilingual text encoding in character replacement |

The `peft` library enables efficient fine-tuning of the animation model using techniques like LoRA (Low-Rank Adaptation).

Sources: [requirements_animate.txt:2,8]()

### Video Processing and Utilities

| Package | Purpose |
|---------|---------|
| `decord` | Efficient video decoding for processing source videos |
| `pandas` | Data manipulation for tracking faces across frames |
| `matplotlib` | Visualization of face detection and segmentation results |
| `loguru` | Enhanced logging for preprocessing pipeline |

Sources: [requirements_animate.txt:1,4-5,7]()

```mermaid
graph LR
    subgraph "Animation Preprocessing Pipeline"
        Video["Input Video"]
        Decode["decord<br/>Video decode"]
        SAM["SAM-2<br/>Segmentation"]
        ONNX["onnxruntime<br/>Face detection"]
        Track["pandas<br/>Face tracking"]
        Masks["Segmentation masks"]
    end
    
    subgraph "Animation Inference"
        MasksIn["Masks"]
        PEFT["peft<br/>LoRA adapters"]
        WanAnimate["WanAnimate model"]
        Output["Animated output"]
    end
    
    Video --> Decode
    Decode --> SAM
    Decode --> ONNX
    SAM --> Track
    ONNX --> Track
    Track --> Masks
    
    Masks --> MasksIn
    MasksIn --> WanAnimate
    PEFT --> WanAnimate
    WanAnimate --> Output
    
    style Video fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Animation Dependency Usage in Preprocessing and Inference**

Sources: [requirements_animate.txt]()

## Dependency Installation Strategy

The modular dependency structure allows for efficient installation based on intended use case:

### Installation Commands

```bash
# Base system (T2V, I2V, TI2V)
pip install -r requirements.txt

# S2V additional dependencies
pip install -r requirements_s2v.txt

# Animation additional dependencies
pip install -r requirements_animate.txt

# Complete installation (all features)
pip install -r requirements.txt
pip install -r requirements_s2v.txt
pip install -r requirements_animate.txt
```

### Installation Order Considerations

1. **Base dependencies first**: Always install `requirements.txt` before task-specific requirements
2. **Torch installation**: Ensure PyTorch >=2.4.0 with appropriate CUDA version for GPU support
3. **FlashAttention compilation**: The `flash_attn` package requires compilation against the installed PyTorch version
4. **SAM-2 from source**: The SAM-2 git installation must occur after base dependencies are installed

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Version Constraints and Compatibility

### Critical Version Pins

Several packages have explicit version constraints to maintain system stability:

| Package | Constraint | Reason |
|---------|-----------|---------|
| `torch` | >=2.4.0 | Required for FSDP improvements and FlashAttention support |
| `transformers` | <=4.51.3 | Upper bound prevents breaking changes in T5 implementation |
| `numpy` | <2 | Prevents NumPy 2.x breaking changes |
| `opencv-python` | >=4.9.0.80 | Minimum version for required video codec support |

### Unconstrained Dependencies

Packages without version constraints are expected to maintain backward compatibility:
- `tqdm`, `easydict`, `ftfy`: Stable utility libraries
- `dashscope`: Vendor SDK with API versioning
- `imageio-ffmpeg`: FFmpeg binary wrapper

### Platform-Specific Considerations

- **FlashAttention**: Requires CUDA-capable GPU with compute capability >=7.5 (Turing or newer)
- **SAM-2**: Requires PyTorch compiled with CUDA support
- **ONNX Runtime**: Automatically detects GPU availability and falls back to CPU

Sources: [requirements.txt:1-16]()

## Dependency Graph

The following diagram shows the hierarchical relationship between major dependency categories and the system components that use them:

```mermaid
graph TB
    subgraph "PyTorch Ecosystem"
        PyTorch["torch>=2.4.0<br/>torchvision>=0.19.0<br/>torchaudio"]
        HF["transformers<br/>tokenizers<br/>accelerate<br/>diffusers"]
        FA["flash_attn"]
    end
    
    subgraph "Video/Image Processing"
        CV["opencv-python>=4.9.0.80"]
        IO["imageio[ffmpeg]<br/>imageio-ffmpeg"]
        Decord["decord"]
    end
    
    subgraph "Audio Processing"
        Audio["librosa<br/>pyworld<br/>openai-whisper"]
        TTS["CosyVoice deps:<br/>HyperPyYAML<br/>omegaconf<br/>hydra-core"]
        ONNX["onnxruntime"]
    end
    
    subgraph "Model Utilities"
        Utils["numpy<br/>tqdm<br/>easydict<br/>ftfy"]
        Cloud["dashscope<br/>modelscope"]
        PEFT["peft<br/>sentencepiece"]
    end
    
    subgraph "Computer Vision"
        SAM["SAM-2<br/>pandas<br/>matplotlib"]
    end
    
    subgraph "System Components"
        T2V_I2V_TI2V["T2V / I2V / TI2V"]
        S2V_Task["S2V"]
        Animate_Task["Animation"]
    end
    
    PyTorch --> T2V_I2V_TI2V
    HF --> T2V_I2V_TI2V
    FA --> T2V_I2V_TI2V
    CV --> T2V_I2V_TI2V
    IO --> T2V_I2V_TI2V
    Utils --> T2V_I2V_TI2V
    Cloud --> T2V_I2V_TI2V
    
    PyTorch --> S2V_Task
    HF --> S2V_Task
    Audio --> S2V_Task
    TTS --> S2V_Task
    ONNX --> S2V_Task
    Decord --> S2V_Task
    
    PyTorch --> Animate_Task
    HF --> Animate_Task
    SAM --> Animate_Task
    ONNX --> Animate_Task
    PEFT --> Animate_Task
    Decord --> Animate_Task
    
    style PyTorch fill:#f9f9f9
    style HF fill:#f9f9f9
    style T2V_I2V_TI2V fill:#f9f9f9
    style S2V_Task fill:#f9f9f9
    style Animate_Task fill:#f9f9f9
```

**Diagram: Complete Dependency Graph by Task**

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Summary

The Wan2.2 dependency structure consists of:

- **16 base packages** in `requirements.txt` supporting T2V, I2V, and TI2V tasks
- **19 additional packages** in `requirements_s2v.txt` for S2V audio processing and TTS
- **8 additional packages** in `requirements_animate.txt` for animation and segmentation

This modular approach minimizes installation overhead while supporting the full range of video generation capabilities. Critical version constraints ensure compatibility with the diffusion model architecture and distributed inference infrastructure.

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

---

