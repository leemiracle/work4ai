<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

EchoMimic is an audio-driven portrait animation system that generates realistic videos of talking faces synchronized with audio input. This document provides a high-level introduction to the EchoMimic repository, explaining its core functionality, key components, and available interfaces. For detailed information about the system architecture, see [System Architecture](#2).

## What is EchoMimic?

EchoMimic is a diffusion-based system for creating lifelike portrait animations from a reference image and audio input. Developed by Ant Group's Terminal Technology Department, it uses advanced deep learning techniques to generate realistic facial animations that synchronize with speech or singing.

```mermaid
flowchart TD
    subgraph "EchoMimic System"
        RI["Reference Image"] --> FP["Face Processing"]
        AI["Audio Input"] --> AP["Audio Processing"]
        OP["Optional Pose Data"] --> PP["Pose Processing"]

        FP & AP & PP --> DP["Diffusion Pipeline"]
        DP --> OV["Output Video"]
    end
```

Sources: [README.md:1-20]()

## Key Features and Capabilities

EchoMimic offers several key capabilities for portrait animation:

1. **Audio-Driven Animation**: Generates facial animation synchronized with speech or singing in multiple languages
2. **Pose-Driven Animation**: Controls facial movements using pose data
3. **Combined Audio and Pose Animation**: Synchronizes with both audio and facial landmark data
4. **Accelerated Inference**: Provides faster versions of the pipelines with 10x speedup

The system supports both English and Mandarin Chinese speech, as well as singing performances, and can be used through multiple interfaces.

```mermaid
graph TD
    subgraph "Animation Modes"
        AD["Audio-Driven"]
        PD["Pose-Driven"]
        APD["Audio+Pose-Driven"]
    end
    
    subgraph "Language Support"
        EN["English"]
        CN["Chinese"]
        SI["Singing"]
    end
    
    subgraph "Interfaces"
        CLI["Command Line"]
        WebUI["Web GUI"]
        ComfyUI["ComfyUI"]
    end
    
    AD & PD & APD ----> AVP["Audio2VideoPipeline"]
    AD & PD & APD ----> APVP["AudioPose2VideoPipeline"]
    
    AVP & APVP --> STD["Standard Speed"]
    AVP & APVP --> ACC["Accelerated (10x)"]
    
    STD & ACC --> EN & CN & SI
    
    STD & ACC --> CLI & WebUI & ComfyUI
```

Sources: [README.md:27-43](), [README.md:46-135]()

## System Components

The EchoMimic system consists of several key components:

| Component | Description |
|-----------|-------------|
| Variational Autoencoder (VAE) | Encodes reference images into latent space and decodes latents back to pixel space |
| Reference UNet | Processes reference image to extract identity features |
| Denoising UNet | Performs diffusion-based image generation guided by audio and/or pose features |
| Face Locator | Detects and processes faces in reference images |
| Audio Processor | Extracts audio features from input audio using Whisper |
| Motion Module | Controls temporal consistency in generated animations |

```mermaid
classDiagram
    class "Audio2VideoPipeline" {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +face_locator
        +scheduler
        +__call__(ref_image, audio_path, face_mask)
    }
    
    class "AudioPose2VideoPipeline" {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +face_locator
        +scheduler
        +__call__(ref_image, audio_path, face_mask_tensor, pose_data)
    }
    
    class "AudioFeatureExtractor" {
        +audio2feat()
        +feature2chunks()
        +get_sliced_feature()
    }
    
    class "FaceLocator" {
        +forward()
    }
    
    class "ReferenceAttentionControl" {
        +mode
        +update()
        +clear()
    }
    
    "Audio2VideoPipeline" --> "AudioFeatureExtractor": uses
    "Audio2VideoPipeline" --> "FaceLocator": uses
    "Audio2VideoPipeline" --> "ReferenceAttentionControl": uses
    
    "AudioPose2VideoPipeline" --> "AudioFeatureExtractor": uses
    "AudioPose2VideoPipeline" --> "FaceLocator": uses
    "AudioPose2VideoPipeline" --> "ReferenceAttentionControl": uses
```

Sources: [README.md:180-198]()

## Inference Pipelines

EchoMimic offers four primary inference pipelines:

1. **Audio2VideoPipeline**: Standard audio-driven animation
2. **AudioPose2VideoPipeline**: Audio and pose-driven animation
3. **Audio2VideoPipeline (Accelerated)**: Faster version of audio-driven animation
4. **AudioPose2VideoPipeline (Accelerated)**: Faster version of audio and pose-driven animation

```mermaid
flowchart TD
    subgraph "Input Processing"
        RI["Reference Image"] --> FD["Face Detection (MTCNN)"]
        FD --> FC["Face Cropping"]
        
        AI["Audio Input"] --> AP["Audio Processor (Whisper)"]
        AP --> AF["Audio Feature Extraction"]
        
        PD["Pose Data"] --> PM["Face Mesh Visualization"]
        PM --> PF["Pose Feature Tensor"]
    end
    
    subgraph "Diffusion Process"
        FC --> VAE_E["VAE Encoder"]
        VAE_E --> LAT["Latent Space"]
        
        LAT --> REF["Reference UNet"]
        REF --> ATTN["Attention Control"]
        
        AF & PF & ATTN --> DEN["Denoising UNet"]
        DEN --> DIFF["Diffusion Steps"]
        DIFF --> FIN["Final Latents"]
        
        FIN --> VAE_D["VAE Decoder"]
        VAE_D --> FRAMES["Video Frames"]
    end
    
    FRAMES --> VA["Video Assembly"]
    AI --> VA
    VA --> OUT["Final Animation"]
```

Sources: [README.md:200-242]()

## User Interfaces

Users can interact with EchoMimic through multiple interfaces:

| Interface | Description | Entry Point |
|-----------|-------------|-------------|
| Command Line | Python scripts for direct inference | `infer_audio2vid.py`, `infer_audio2vid_pose.py`, `infer_audio2vid_acc.py`, `infer_audio2vid_pose_acc.py` |
| Web GUI | Browser-based graphical interface | `webgui.py` |
| ComfyUI | Node-based interface integration | ComfyUI_EchoMimic extension |

```mermaid
graph TD
    USER["User"] --> CLI["Command Line Interface"]
    USER --> WEBUI["Web GUI (webgui.py)"]
    USER --> COMFY["ComfyUI Integration"]
    
    CLI --> A2V["infer_audio2vid.py"]
    CLI --> A2VP["infer_audio2vid_pose.py"]
    CLI --> A2VA["infer_audio2vid_acc.py"]
    CLI --> A2VPA["infer_audio2vid_pose_acc.py"]
    
    A2V & A2VA --> AVP["Audio2VideoPipeline"]
    A2VP & A2VPA --> APVP["AudioPose2VideoPipeline"]
    
    WEBUI --> WU["Web Interface"]
    WU --> AVP & APVP
    
    COMFY --> CU["Node-based Interface"]
    CU --> AVP & APVP
    
    AVP & APVP --> OUT["Generated Video"]
```

Sources: [README.md:202-252]()

## Installation and Usage

EchoMimic requires Python 3.8/3.10/3.11 and CUDA 11.7+. It has been tested on GPUs including A100, RTX4090D, and V100. The repository includes pretrained models and provides inference scripts for different use cases.

For detailed installation instructions and usage examples, see [Installation Guide](#7) and [Usage Examples](#8).

Sources: [README.md:139-165]()

---

