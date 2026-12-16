<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v3 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [asset/echomimicv3.jpg](asset/echomimicv3.jpg)
- [asset/wechat_group.png](asset/wechat_group.png)

</details>



## Purpose and Scope

This document provides an introduction to EchoMimicV3, a 1.3 billion parameter multi-modal human animation generation system. It covers the system's core capabilities, high-level architecture, and key components. For detailed installation and setup instructions, see [Getting Started](#2). For technical implementation details, see [System Architecture](#3). For usage examples and configuration, see [Inference and Usage](#4).

## What is EchoMimicV3

EchoMimicV3 is a unified multi-modal and multi-task human animation system that generates realistic human animations from multiple input types. It represents the third generation in the EchoMimic series, following EchoMimicV1 (portrait animations with landmark conditioning) and EchoMimicV2 (semi-body animation with simplified pipeline).

The system processes four primary input modalities:
- **Text prompts** describing the desired animation
- **Audio files** providing speech or voice data for lip synchronization
- **Reference images** serving as the base portrait for animation
- **Face masks** defining facial regions and coordinates

EchoMimicV3 generates synchronized video output where the reference person appears to speak the provided audio while following the text prompt description.

**Sources:** [README.md:1-149]()

## System Capabilities

EchoMimicV3 supports multiple animation types and configurations:

| Feature | Description | Configuration |
|---------|-------------|---------------|
| **Talking Head** | Portrait-focused animations | 5 sampling steps |
| **Talking Body** | Semi-body animations | 15-25 sampling steps |
| **Long Video Generation** | Extended sequences >138 frames | Long Video CFG enabled |
| **Multi-language Support** | English and Chinese speech | Wav2Vec2 audio encoder |
| **GPU Optimization** | Memory-efficient inference | TeaCache threshold 0-0.1 |

The system provides fine-grained control through configuration parameters:
- **Audio CFG (2-3)**: Controls lip synchronization quality
- **Text CFG (4-6)**: Controls prompt adherence
- **Sampling Steps**: Adjusts generation quality vs speed tradeoff

**Sources:** [README.md:114-118]()

## High-Level System Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        TXT["Text Prompts"]
        AUD["Audio WAV Files"]
        IMG["Reference Images"]
        MSK["Face Masks"]
    end
    
    subgraph "EchoMimicV3 Core System"
        subgraph "Feature Encoders"
            T5["WanT5EncoderModel"]
            W2V["Wav2Vec2Model"]
            CLIP["CLIPModel"]
        end
        
        subgraph "Generation Pipeline"
            PIPELINE["WanFunInpaintAudioPipeline"]
            TRANS["WanTransformer3D"]
            VAE["AutoencoderKLWan"]
        end
        
        subgraph "Inference Engine"
            INFER["infer.py"]
            SCHED["Flow Schedulers"]
        end
    end
    
    subgraph "Foundation Models"
        WAN["Wan2.1-Fun-1.3B-InP"]
        W2VBASE["wav2vec2-base-960h"]
    end
    
    subgraph "Output Generation"
        OUT["Human Animation Videos"]
    end
    
    TXT --> T5
    AUD --> W2V
    IMG --> CLIP
    MSK --> PIPELINE
    
    T5 --> PIPELINE
    W2V --> PIPELINE
    CLIP --> PIPELINE
    
    PIPELINE --> TRANS
    TRANS --> VAE
    VAE --> OUT
    
    INFER --> PIPELINE
    SCHED --> TRANS
    
    WAN --> TRANS
    W2VBASE --> W2V
```

**Sources:** [README.md:96-108]()

## Core Model Components

The system integrates multiple specialized neural network components, each serving a specific role in the multi-modal processing pipeline:

```mermaid
graph LR
    subgraph "Multi-Modal Encoders"
        TXT_IN["Text Input"] --> T5_ENC["WanT5EncoderModel<br/>Text Feature Extraction"]
        AUD_IN["Audio Input"] --> W2V_ENC["Wav2Vec2Model<br/>Speech Feature Extraction"]
        IMG_IN["Image Input"] --> CLIP_ENC["CLIPModel<br/>Visual Feature Extraction"]
    end
    
    subgraph "Unified Processing Core"
        T5_ENC --> TRANSFORMER["WanTransformer3D<br/>1.3B Parameter<br/>Audio-Mask Diffusion Model"]
        W2V_ENC --> TRANSFORMER
        CLIP_ENC --> TRANSFORMER
        MASK_IN["Face Masks"] --> TRANSFORMER
    end
    
    subgraph "Generation Backend"
        TRANSFORMER --> VAE_DEC["AutoencoderKLWan<br/>Video VAE Decoder"]
        VAE_DEC --> VIDEO_OUT["Generated Animation Frames"]
    end
    
    subgraph "Foundation Layer"
        BASE_MODEL["Wan2.1-Fun-1.3B-InP<br/>Base Foundation Model"] --> TRANSFORMER
    end
```

The `WanTransformer3D` serves as the central processing unit, integrating features from all modalities and generating temporally coherent animations. The `AutoencoderKLWan` VAE handles the final video frame synthesis, converting latent representations to pixel-space video frames.

**Sources:** [README.md:96-108]()

## Model Organization Structure

The system requires specific model organization as defined in the model preparation section:

```mermaid
graph TD
    subgraph "Model Directory Structure"
        ROOT["./models/"]
        
        subgraph "Foundation Models"
            WAN_DIR["Wan2.1-Fun-1.3B-InP/"]
            W2V_DIR["wav2vec2-base-960h/"]
        end
        
        subgraph "EchoMimicV3 Weights"
            TRANS_DIR["transformer/"]
            WEIGHTS["diffusion_pytorch_model.safetensors"]
        end
    end
    
    ROOT --> WAN_DIR
    ROOT --> W2V_DIR
    ROOT --> TRANS_DIR
    TRANS_DIR --> WEIGHTS
    
    subgraph "Hugging Face Sources"
        HF_WAN["🤗 alibaba-pai/Wan2.1-Fun-1.3B-InP"]
        HF_W2V["🤗 facebook/wav2vec2-base-960h"]
        HF_ECHO["🤗 BadToBest/EchoMimicV3"]
    end
    
    HF_WAN -.-> WAN_DIR
    HF_W2V -.-> W2V_DIR
    HF_ECHO -.-> WEIGHTS
```

The main inference entry point is implemented in `infer.py`, which orchestrates the entire pipeline from input processing through final video generation.

**Sources:** [README.md:100-108](), [README.md:111-112]()

## Evolution from Previous Versions

EchoMimicV3 represents a significant architectural advancement over previous iterations:

| Version | Focus | Key Features |
|---------|-------|--------------|
| **EchoMimicV1** | Portrait animations | Editable landmark conditioning |
| **EchoMimicV2** | Semi-body animation | Simplified pipeline, faster inference |
| **EchoMimicV3** | Multi-modal unification | 1.3B parameters, unified multi-task system |

The V3 architecture consolidates multiple specialized models into a single 1.3 billion parameter system, enabling more coherent multi-modal processing and improved generation quality across different animation types.

**Sources:** [README.md:42-45]()

---

