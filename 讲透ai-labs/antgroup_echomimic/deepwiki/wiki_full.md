# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [infer_audio2vid.py](infer_audio2vid.py)
- [requirements.txt](requirements.txt)
- [src/models/whisper/audio2feature.py](src/models/whisper/audio2feature.py)

</details>



This document provides a comprehensive overview of the EchoMimic system architecture, detailing the components that enable audio-driven portrait animation and how they interact to generate realistic talking face videos. For specific information about each core component, see [Core Components](#2.1), and for pipeline implementations, see [Pipelines](#3).

## System Overview

EchoMimic generates realistic talking-head videos by synchronizing facial movements with input audio. The system follows a diffusion-based approach with specialized components for face detection, audio processing, and video generation.

```mermaid
flowchart TD
    subgraph "Input"
        RefImg["Reference Image"]
        Audio["Audio File"]
        OptPose["Optional Pose Data"]
    end

    subgraph "Core Processing"
        FaceDetect["Face Detection (MTCNN)"]
        AudioProc["Audio Processing (Whisper)"]
        PoseProc["Pose Processing (Optional)"]
    end

    subgraph "Model Components"
        VAE["Variational Autoencoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        FaceLoc["Face Locator"]
        MotionMod["Motion Module"]
    end

    subgraph "Pipeline"
        Pipe["Audio2VideoPipeline or
        AudioPose2VideoPipeline"]
    end

    subgraph "Output"
        Video["Generated Video"]
    end

    RefImg --> FaceDetect
    FaceDetect --> Pipe
    Audio --> AudioProc
    AudioProc --> Pipe
    OptPose --> PoseProc
    PoseProc --> Pipe

    VAE --> Pipe
    RefUNet --> Pipe
    DenoiseUNet --> Pipe
    FaceLoc --> Pipe
    MotionMod --> Pipe

    Pipe --> Video
```

Sources: [README.md:99-136](), [infer_audio2vid.py:108-175]()

## Component Architecture

The EchoMimic system consists of specialized models and processors that work together to generate realistic video animations:

```mermaid
classDiagram
    class DiffusionPipeline {
        <<abstract>>
    }
    
    class Audio2VideoPipeline {
        +vae: AutoencoderKL
        +reference_unet: UNet2DConditionModel
        +denoising_unet: EchoUNet3DConditionModel
        +audio_guider: Audio2Feature
        +face_locator: FaceLocator
        +scheduler: DDIMScheduler
        +__call__(ref_image, audio_path, face_mask)
    }
    
    class AudioPose2VideoPipeline {
        +vae: AutoencoderKL
        +reference_unet: UNet2DConditionModel
        +denoising_unet: EchoUNet3DConditionModel
        +audio_guider: Audio2Feature
        +face_locator: FaceLocator
        +scheduler: DDIMScheduler
        +__call__(ref_image, audio_path, face_mask, pose_data)
    }
    
    class Audio2Feature {
        +model: Whisper
        +audio2feat(audio_path)
        +feature2chunks(feature_array, fps)
        +get_sliced_feature(feature_array, vid_idx, fps)
    }
    
    class FaceLocator {
        +forward()
    }
    
    class AutoencoderKL {
        +encode(x)
        +decode(z)
    }
    
    class UNet2DConditionModel {
        +forward()
    }
    
    class EchoUNet3DConditionModel {
        +forward()
    }
    
    DiffusionPipeline <|-- Audio2VideoPipeline
    DiffusionPipeline <|-- AudioPose2VideoPipeline
    
    Audio2VideoPipeline --> AutoencoderKL
    Audio2VideoPipeline --> UNet2DConditionModel
    Audio2VideoPipeline --> EchoUNet3DConditionModel
    Audio2VideoPipeline --> Audio2Feature
    Audio2VideoPipeline --> FaceLocator
    
    AudioPose2VideoPipeline --> AutoencoderKL
    AudioPose2VideoPipeline --> UNet2DConditionModel
    AudioPose2VideoPipeline --> EchoUNet3DConditionModel
    AudioPose2VideoPipeline --> Audio2Feature
    AudioPose2VideoPipeline --> FaceLocator
```

Sources: [README.md:182-198](), [infer_audio2vid.py:110-175]()

## Model Components

### Variational Autoencoder (VAE)

The VAE handles the encoding of the reference image into a latent representation and the decoding of generated latents back into image frames. EchoMimic uses the `sd-vae-ft-mse` model:

```mermaid
flowchart LR
    RefImage["Reference Image"] --> Encoder["VAE Encoder"]
    Encoder --> LatentSpace["Latent Representation"]
    ResultLatents["Final Latents"] --> Decoder["VAE Decoder"]
    Decoder --> VideoFrames["Generated Video Frames"]
```

Sources: [infer_audio2vid.py:110-113](), [README.md:187-188]()

### UNet Models

EchoMimic employs two specialized UNet models:

1. **Reference UNet**: Processes the reference image to extract style and appearance information
2. **Denoising UNet**: A 3D UNet that handles the temporal dimension and integrates audio features

The denoising UNet can optionally include a motion module for improved temporal consistency:

```mermaid
flowchart TD
    RefLatent["Reference Latent"] --> RefUNet["Reference UNet"]
    RefUNet --> StyleInfo["Style & Appearance Information"]
    
    subgraph "Denoising UNet"
        Base["Base UNet"]
        MotionMod["Motion Module (Optional)"]
        AudioFeat["Audio Features Input"]
        PoseFeat["Pose Features (Optional)"]
    end
    
    NoisedLatent["Noised Latent"] --> Base
    AudioFeat --> Base
    PoseFeat --> Base
    StyleInfo --> Base
    Base <--> MotionMod
    Base --> DenoisedLatent["Denoised Latent"]
```

Sources: [infer_audio2vid.py:115-148](), [README.md:185-186](), [README.md:189-190]()

### Face Locator and Audio Processor

The system uses specialized components to process faces and audio:

```mermaid
flowchart LR
    subgraph "Face Processing"
        RefImg["Reference Image"] --> MTCNN["MTCNN Detector"]
        MTCNN --> FaceBox["Face Bounding Box"]
        FaceBox --> Mask["Face Mask Generation"]
        RefImg --> Crop["Face Cropping"]
        FaceBox --> Crop
        Crop --> CroppedFace["Cropped Face"]
    end
    
    subgraph "Audio Processing"
        Audio["Audio File"] --> Whisper["Whisper Model"]
        Whisper --> Features["Audio Features"]
        Features --> Chunker["Feature Chunker"]
        Chunker --> ChunkedFeatures["Chunked Features"]
    end
```

Sources: [infer_audio2vid.py:150-160](), [README.md:191-192](), [src/models/whisper/audio2feature.py:8-116]()

## Pipeline Architecture

EchoMimic offers two main pipelines, each with standard and accelerated variants:

1. **Audio2VideoPipeline**: Standard audio-driven portrait animation
2. **AudioPose2VideoPipeline**: Audio-driven animation with additional pose control

The pipelines follow this general workflow:

```mermaid
flowchart TD
    RefImg["Reference Image"] --> FaceProc["Face Processing"]
    Audio["Audio File"] --> AudioProc["Audio Processing"]
    OptPose["Optional Pose Data"] --> PoseProc["Pose Processing"]
    
    FaceProc --> VAEEncode["VAE Encoding"]
    VAEEncode --> LatentRef["Latent Reference"]
    
    LatentRef --> RefUNet["Reference UNet"]
    RefUNet --> AttControl["Attention Control"]
    
    subgraph "Diffusion Process"
        InitNoise["Initialize Noise"]
        Denoise["Denoising Steps"]
        FinalLatent["Final Latent"]
    end
    
    AttControl --> Denoise
    AudioProc --> Denoise
    PoseProc --> Denoise
    
    InitNoise --> Denoise
    Denoise --> FinalLatent
    
    FinalLatent --> VAEDecode["VAE Decoding"]
    VAEDecode --> Frames["Video Frames"]
    
    Frames --> Assemble["Video Assembly"]
    Audio --> Assemble
    Assemble --> FinalVideo["Final Video with Audio"]
```

Sources: [infer_audio2vid.py:168-252](), [README.md:180-198]()

## Context Window Processing

Due to memory constraints, EchoMimic processes videos in chunks with overlapping frames to maintain temporal coherence:

```mermaid
flowchart TD
    subgraph "Context Window Parameters"
        ContextFrames["Context Frames"]
        ContextOverlap["Context Overlap"]
    end
    
    subgraph "Video Processing"
        Frames["All Required Frames"]
        Window1["Window 1: 0-12"]
        Window2["Window 2: 9-21"]
        Window3["Window 3: 18-30"]
        Result["Combined Result"]
    end
    
    Frames --> Window1
    Frames --> Window2
    Frames --> Window3
    
    Window1 --> Result
    Window2 --> Result
    Window3 --> Result
    
    ContextFrames --> Window1
    ContextFrames --> Window2
    ContextFrames --> Window3
    
    ContextOverlap --> Window1
    ContextOverlap --> Window2
    ContextOverlap --> Window3
```

Sources: [infer_audio2vid.py:61-62](), [infer_audio2vid.py:236-238]()

## Data Flow

The complete data flow through the EchoMimic system is as follows:

1. Input processing:
   - Face detection, cropping, and mask generation from reference image
   - Audio feature extraction using Whisper
   - Optional pose data processing

2. Latent space processing:
   - VAE encoding of reference image to latent space
   - Reference UNet processing for style and appearance information
   - Initialization of noise for diffusion process

3. Diffusion process:
   - Iterative denoising with audio and optional pose features
   - Context window processing for memory efficiency

4. Output generation:
   - VAE decoding of final latents to image frames
   - Video assembly with audio synchronization

The following table outlines the key components and their configurations:

| Component | Source Model | EchoMimic Model |
|-----------|--------------|-----------------|
| VAE | sd-vae-ft-mse | N/A (used as-is) |
| Reference UNet | sd-image-variations-diffusers | reference_unet.pth |
| Denoising UNet | sd-image-variations-diffusers | denoising_unet.pth |
| Motion Module | N/A | motion_module.pth |
| Face Locator | N/A | face_locator.pth |
| Audio Processor | whisper_tiny.pt | N/A (used as-is) |

Sources: [README.md:180-198](), [infer_audio2vid.py:108-175](), [infer_audio2vid.py:224-252]()

## Inference Pipeline Configuration

The system provides multiple configuration options through command-line arguments and configuration files:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        AnimConfig["animation.yaml"]
        AnimPoseConfig["animation_pose.yaml"]
        AnimAccConfig["animation_acc.yaml"]
        AnimPoseAccConfig["animation_pose_acc.yaml"]
    end
    
    subgraph "Entry Points"
        InferAudio["infer_audio2vid.py"]
        InferAudioPose["infer_audio2vid_pose.py"]
        InferAudioAcc["infer_audio2vid_acc.py"]
        InferAudioPoseAcc["infer_audio2vid_pose_acc.py"]
    end
    
    subgraph "Pipeline Parameters"
        ContextFrames["Context Frames"]
        ContextOverlap["Context Overlap"]
        CFG["Classifier-Free Guidance"]
        Steps["Diffusion Steps"]
        Resolution["Width & Height"]
        SampleRate["Audio Sample Rate"]
        FPS["Video FPS"]
    end
    
    AnimConfig --> InferAudio
    AnimPoseConfig --> InferAudioPose
    AnimAccConfig --> InferAudioAcc
    AnimPoseAccConfig --> InferAudioPoseAcc
    
    ContextFrames & ContextOverlap & CFG & Steps & Resolution & SampleRate & FPS --> InferAudio
    ContextFrames & ContextOverlap & CFG & Steps & Resolution & SampleRate & FPS --> InferAudioPose
    ContextFrames & ContextOverlap & CFG & Steps & Resolution & SampleRate & FPS --> InferAudioAcc
    ContextFrames & ContextOverlap & CFG & Steps & Resolution & SampleRate & FPS --> InferAudioPoseAcc
```

Sources: [infer_audio2vid.py:51-72](), [infer_audio2vid.py:94-105](), [README.md:200-242]()

## Dependencies and Requirements

EchoMimic requires the following core dependencies:

| Category | Dependencies |
|----------|--------------|
| Core ML | torch, torchvision, torchaudio, diffusers |
| Audio Processing | whisper (via transformers) |
| Face Processing | facenet_pytorch, opencv-python |
| Video Processing | moviepy, ffmpeg-python |
| Configuration | omegaconf |
| UI | gradio (for Web GUI) |

The system has been tested on hardware configurations including A100 (80GB), RTX4090 (24GB), and V100 (16GB) GPUs.

Sources: [requirements.txt:1-18](), [README.md:139-153]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)

</details>



This document details the key components that form the foundation of the EchoMimic system for audio-driven portrait animation. It covers the essential models and modules that enable the generation of realistic talking face videos from audio inputs. For information about how these components are assembled into functional pipelines, see [Pipelines](#3).

## Overview

EchoMimic's architecture consists of several specialized neural network components that work together to transform audio and reference images into synchronized talking face videos. The core components include:

- **Variational Autoencoder (VAE)** - For encoding/decoding between image and latent space
- **Reference UNet** - Processes the reference image in latent space
- **Denoising UNet** - Handles the temporal diffusion process for video generation
- **Motion Module** - Enables temporal coherence in generated videos
- **Face Locator** - Helps with face detection and masking
- **Audio Processor** - Extracts features from audio input using Whisper

```mermaid
flowchart TD
    subgraph "Core Components"
        VAE["Variational Autoencoder (VAE)"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        MotionModule["Motion Module"]
        FaceLocator["Face Locator"]
        AudioProc["Audio Processor (Whisper)"]
    end

    VAE -->|"Encodes/Decodes"| Latents["Latent Representations"]
    RefUNet -->|"Reference Processing"| AttControl["Attention Control"]
    AudioProc -->|"Audio Features"| DenoiseUNet
    MotionModule -->|"Temporal Coherence"| DenoiseUNet
    FaceLocator -->|"Face Detection & Masking"| Preprocessing["Input Preprocessing"]
    AttControl --> DenoiseUNet
    DenoiseUNet -->|"Diffusion Process"| Latents
```

Sources: [infer_audio2vid.py:108-161](), [infer_audio2vid_pose.py:88-144]()

## Variational Autoencoder (VAE)

The VAE is responsible for encoding reference images into a latent space and decoding generated latents back into images.

### Implementation Details

- **Model**: AutoencoderKL
- **Pretrained Model**: "sd-vae-ft-mse"
- **Functions**:
  - Encodes reference images into latent space
  - Decodes generated latents into video frames

```mermaid
flowchart LR
    RefImg["Reference Image"] -->|"Input"| VAE_Enc["VAE Encoder"]
    VAE_Enc -->|"Creates"| Latent["Latent Representation"]
    
    GenLatent["Generated Latent"] -->|"Input"| VAE_Dec["VAE Decoder"]
    VAE_Dec -->|"Produces"| Frames["Video Frames"]
    
    subgraph "AutoencoderKL"
        VAE_Enc
        VAE_Dec
    end
```

In the inference scripts, the VAE is initialized with:

```python
vae = AutoencoderKL.from_pretrained(
    config.pretrained_vae_path,
).to("cuda", dtype=weight_dtype)
```

Sources: [infer_audio2vid.py:110-113](), [infer_audio2vid_pose.py:90-93]()

## Reference UNet

The Reference UNet processes the reference image in latent space to create an attention control mechanism that guides the generation process.

### Implementation Details

- **Model**: UNet2DConditionModel
- **Pretrained Base**: "sd-image-variations-diffusers"
- **Functions**:
  - Processes latent representations of the reference image
  - Creates attention control mechanism for the denoising process

```mermaid
flowchart LR
    Latent["Latent Representation"] -->|"Input"| RefUNet["UNet2DConditionModel"]
    RefUNet -->|"Output"| AttControl["Reference Attention Control"]
    
    subgraph "Reference UNet"
        RefUNet
    end
```

Initialization code:

```python
reference_unet = UNet2DConditionModel.from_pretrained(
    config.pretrained_base_model_path,
    subfolder="unet",
).to(dtype=weight_dtype, device=device)
reference_unet.load_state_dict(
    torch.load(config.reference_unet_path, map_location="cpu"),
)
```

Sources: [infer_audio2vid.py:115-122](), [infer_audio2vid_pose.py:96-102]()

## Denoising UNet

The Denoising UNet is the central component for the diffusion process that generates the video frames.

### Implementation Details

- **Model**: EchoUNet3DConditionModel
- **Base Model**: Initialized from a 2D model and extended for 3D (temporal) processing
- **Integration with Motion Module**: Optional for enhanced temporal coherence
- **Functions**:
  - Performs the diffusion process that generates the video
  - Integrates audio features, pose features (if available), and reference attention control
  - Manages temporal consistency across video frames

```mermaid
flowchart TD
    AttControl["Attention Control"] -->|"Guides"| DenoiseUNet["EchoUNet3DConditionModel"]
    AudioFeat["Audio Features"] -->|"Conditions"| DenoiseUNet
    PoseFeat["Pose Features (Optional)"] -->|"Conditions"| DenoiseUNet
    MotionMod["Motion Module (Optional)"] -->|"Enhances"| DenoiseUNet
    
    DenoiseUNet -->|"Diffusion Process"| GenLatent["Generated Latent"]
    
    subgraph "Denoising UNet"
        DenoiseUNet
        MotionMod
    end
```

The Denoising UNet's initialization depends on whether a motion module is available:

```python
if os.path.exists(config.motion_module_path):
    # stage1 + stage2
    denoising_unet = EchoUNet3DConditionModel.from_pretrained_2d(
        config.pretrained_base_model_path,
        config.motion_module_path,
        subfolder="unet",
        unet_additional_kwargs=infer_config.unet_additional_kwargs,
    ).to(dtype=weight_dtype, device=device)
else:
    # only stage1
    denoising_unet = EchoUNet3DConditionModel.from_pretrained_2d(
        config.pretrained_base_model_path,
        "",
        subfolder="unet",
        unet_additional_kwargs={
            "use_motion_module": False,
            "unet_use_temporal_attention": False,
            "cross_attention_dim": infer_config.unet_additional_kwargs.cross_attention_dim
        }
    ).to(dtype=weight_dtype, device=device)
```

Sources: [infer_audio2vid.py:124-148](), [infer_audio2vid_pose.py:104-128]()

## Motion Module

The Motion Module enhances the Denoising UNet by providing specialized functionality for temporal coherence in video generation.

### Implementation Details

- **Integration**: Loaded as part of the Denoising UNet initialization
- **Functions**:
  - Enables temporal attention mechanisms
  - Ensures smooth transitions between frames
  - Improves overall video quality and realism

The Motion Module is integrated with the Denoising UNet during initialization when the path to the motion module is provided. It adds temporal understanding to the otherwise 2D UNet architecture.

Sources: [infer_audio2vid.py:125-132](), [infer_audio2vid_pose.py:105-112]()

## Face Locator

The Face Locator is responsible for face detection, cropping, and mask generation operations.

### Implementation Details

- **Model**: FaceLocator
- **Input Resolution**: 320×320
- **Architecture**: Block-based with increasing channel counts (16, 32, 96, 256)
- **Functions**:
  - Detects faces in reference images
  - Generates face masks for guided generation

```mermaid
flowchart LR
    RefImg["Reference Image"] -->|"Input"| FaceLocator["FaceLocator"]
    FaceLocator -->|"Produces"| Mask["Face Mask Tensor"]
    
    subgraph "Face Processing"
        FaceLocator
    end
```

Initialization code:

```python
face_locator = FaceLocator(320, conditioning_channels=1, block_out_channels=(16, 32, 96, 256)).to(
    dtype=weight_dtype, device="cuda"
)
face_locator.load_state_dict(torch.load(config.face_locator_path))
```

Note that for the pose-based pipeline, the `conditioning_channels` parameter is set to 3 instead of 1.

Sources: [infer_audio2vid.py:150-154](), [infer_audio2vid_pose.py:130-135]()

## Audio Processor

The Audio Processor extracts features from audio input to guide the generation of talking face videos.

### Implementation Details

- **Model**: Whisper (tiny.pt)
- **Function**: Extract meaningful audio features that correlate with facial movements
- **Integration**: The extracted features condition the Denoising UNet's generation process

```mermaid
flowchart LR
    Audio["Audio File"] -->|"Input"| Whisper["Whisper Model"]
    Whisper -->|"Extracts"| Features["Audio Features"]
    
    Features -->|"Guides"| Generation["Video Generation"]
    
    subgraph "Audio Processing"
        Whisper
    end
```

Initialization code:

```python
audio_processor = load_audio_model(model_path=config.audio_model_path, device=device)
```

The audio processor is integrated with the pipeline and processes audio inputs to extract features that guide the video generation process.

Sources: [infer_audio2vid.py:157](), [infer_audio2vid_pose.py:139]()

## Component Interactions

The following diagram illustrates how these core components interact within the EchoMimic system:

```mermaid
flowchart TD
    RefImg["Reference Image"] --> MTCNN["MTCNN Face Detector"]
    MTCNN --> FaceCrop["Face Cropping"]
    FaceCrop --> VAE_Enc["VAE Encoder"]
    VAE_Enc --> Latent["Latent Representation"]
    
    Audio["Audio File"] --> Whisper["Whisper Model"]
    Whisper --> AudioFeat["Audio Features"]
    
    Pose["Pose Data (Optional)"] --> FaceMesh["Face Mesh Visualizer"]
    FaceMesh --> PoseFeat["Pose Features"]
    
    Latent --> RefUNet["Reference UNet"]
    RefUNet --> AttControl["Attention Control"]
    
    AudioFeat & PoseFeat & AttControl --> DenoiseUNet["Denoising UNet"]
    MotionMod["Motion Module"] --> DenoiseUNet
    
    DenoiseUNet --> DiffProcess["Diffusion Process"]
    DiffProcess --> FinalLatent["Final Latent"]
    
    FinalLatent --> VAE_Dec["VAE Decoder"]
    VAE_Dec --> Frames["Video Frames"]
    
    Frames & Audio --> FinalVid["Final Video with Audio"]
```

Sources: [infer_audio2vid.py:165-254](), [infer_audio2vid_pose.py:146-248]()

## Component Configuration

The following table summarizes the default configuration used for each core component:

| Component | Configuration Parameter | Value |
|-----------|-------------------------|-------|
| VAE | Pretrained Model | sd-vae-ft-mse |
| Reference UNet | Base Model | sd-image-variations-diffusers |
| Denoising UNet | Motion Module | motion_module.pth |
| Face Locator | Resolution | 320×320 |
| Face Locator | Output Channels | (16, 32, 96, 256) |
| Audio Processor | Model | whisper_tiny.pt |
| Scheduler | Type | DDIMScheduler |
| Context Frames | Default | 12 |
| Context Overlap | Default | 3 |

Sources: [infer_audio2vid.py:50-68](), [infer_audio2vid_pose.py:34-56]()

## Initialization Flow

During system initialization, the components are loaded in the following sequence:

1. Load the VAE from pretrained weights
2. Initialize the Reference UNet from the base model and load specific weights
3. Initialize the Denoising UNet, integrating the Motion Module if available
4. Load the Face Locator with specific weights
5. Initialize the Audio Processor with the Whisper model
6. Set up the scheduler for the diffusion process
7. Assemble all components into the appropriate pipeline

This initialization prepares the system for generating talking face videos from audio input, using a reference image for visual guidance.

Sources: [infer_audio2vid.py:108-161](), [infer_audio2vid_pose.py:88-144]()

---

# Page: Audio Processing

# Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer_audio2vid.py](infer_audio2vid.py)
- [requirements.txt](requirements.txt)
- [src/models/whisper/audio2feature.py](src/models/whisper/audio2feature.py)

</details>



## Purpose and Scope

This document details how EchoMimic processes audio inputs and extracts features to drive the animation of portrait faces. The audio processing system is responsible for converting raw audio into meaningful features that guide the diffusion model in generating synchronized lip movements and facial expressions. This page covers the Whisper model integration, feature extraction process, and how audio features are incorporated into the animation pipeline.

For information about how these features are used in the animation pipelines, see [Pipelines](#3).

## Audio Processing Architecture

The audio processing subsystem in EchoMimic consists of several key components that work together to transform raw audio into usable features for animation guidance.

```mermaid
flowchart TD
    A["Audio File Input"] --> B["Whisper Model"]
    B --> |"transcribe()"| C["Raw Encoder Embeddings"]
    C --> D["Audio2Feature.audio2feat()"]
    D --> E["Feature Array (Nx384)"]
    E --> F["Feature2Chunks Processing"]
    F --> G["get_sliced_feature()"]
    G --> H["Temporal Feature Chunks"]
    H --> I["Animation Pipeline Input"]
```

**Diagram: Audio Processing Workflow**

Sources: [src/models/whisper/audio2feature.py:98-111](), [src/models/whisper/audio2feature.py:82-96](), [src/models/whisper/audio2feature.py:16-46]()

## Whisper Model Integration

EchoMimic uses OpenAI's Whisper model to extract rich audio embeddings. Whisper is a transformer-based speech recognition model that can also be used for feature extraction.

```mermaid
classDiagram
    class "Audio2Feature" {
        -whisper_model_type: str
        -model: WhisperModel
        +__init__(whisper_model_type, model_path, device)
        +audio2feat(audio_path)
        +feature2chunks(feature_array, fps, audio_feat_length)
        +get_sliced_feature(feature_array, vid_idx, audio_feat_length, fps)
        +get_sliced_feature_sparse(feature_array, vid_idx, audio_feat_length, fps)
    }
    
    class "load_audio_model()" {
        +model_path: str
        +device: str
        +returns: Audio2Feature
    }
    
    "Audio2Feature" <-- "load_audio_model()"
```

**Diagram: Audio2Feature Class and Related Functions**

The integration follows these steps:

1. The `Audio2Feature` class is initialized with a specific Whisper model type (default is "tiny")
2. The Whisper model is loaded from a pre-trained checkpoint file
3. The system is configured to run on the specified device (CPU or CUDA)
4. When loaded through the pipeline, the `load_audio_model()` function creates and returns an `Audio2Feature` instance

Key implementation details:
- Default model is "tiny", which provides a good balance between performance and efficiency
- The model is loaded from a pre-trained checkpoint file (default: "whisper_tiny.pt")
- The model can be directed to run on either CPU or GPU

Sources: [src/models/whisper/audio2feature.py:9-15](), [src/models/whisper/audio2feature.py:113-115](), [infer_audio2vid.py:156-157]()

## Audio Feature Extraction Process

The audio feature extraction process converts raw audio files into feature tensors that can guide the animation process.

### Core Audio Feature Extraction

The `audio2feat` method processes an audio file through these steps:

1. The Whisper model transcribes the audio file
2. For each segment in the transcription result:
   - Extract encoder embeddings
   - Transpose the dimensions for proper formatting
   - Determine the appropriate portion of the embeddings based on segment duration
3. Concatenate all segment embeddings into a single feature array

The resulting feature array has dimensions of `[N, 2, 384]`, where:
- `N` is the number of time steps (varies based on audio length)
- `2` represents the number of feature channels
- `384` is the embedding dimension of the Whisper model

```python
# Output shape of audio2feat: [N, 2, 384]
# Where N depends on the audio duration
```

Sources: [src/models/whisper/audio2feature.py:98-111]()

### Feature Chunking and Processing

After extracting the raw features, they need to be processed into appropriate temporal chunks for animation:

1. The `feature2chunks` method divides the continuous feature array into frame-aligned chunks
2. For each video frame index, the method:
   - Computes the corresponding audio feature index (accounting for different sample rates)
   - Calls `get_sliced_feature` to extract the relevant audio features for that frame
   - Creates a window of features around the current time point

The method takes into account the difference between video FPS and audio feature rate (50 Hz).

Sources: [src/models/whisper/audio2feature.py:82-96]()

### Feature Slicing

EchoMimic provides two methods to extract temporal slices of audio features:

1. `get_sliced_feature`: Creates a dense feature window centered on the current frame
   - Takes a video frame index and converts it to the audio feature space
   - Extracts a window of features around that point based on `audio_feat_length` parameter
   - Concatenates and reshapes the features to a fixed dimension

2. `get_sliced_feature_sparse`: Creates a sparse sampling of features around the current frame
   - Provides an alternative sampling approach for specific use cases
   - Samples at discrete time points rather than continuous windows

Both methods ensure that indices stay within valid bounds and handle edge cases appropriately.

Sources: [src/models/whisper/audio2feature.py:16-46](), [src/models/whisper/audio2feature.py:48-79]()

## Audio-Video Synchronization

To ensure proper synchronization between the audio features and video frames, EchoMimic implements a careful timing system:

```mermaid
flowchart TD
    A["Audio Features (50 FPS)"] --> B{"Feature Indexing\nConversion"}
    B --> |"idx = int(vid_idx * 50/fps)"| C["Video Frame\nIndices (e.g., 24 FPS)"]
    
    D["Target Frame"] --> E["audio_feat_length\nParameter [2,2]"]
    E --> F["Feature Window Selection"]
    
    C --> F
    F --> G["5-Frame Feature Window\n(2 past + current + 2 future)"]
    G --> H["Processed Feature Tensor\nfor Animation"]
```

**Diagram: Audio-Video Frame Synchronization**

Key synchronization considerations:
- Audio features are extracted at 50 frames per second
- Video is typically generated at 24 or 25 FPS
- A conversion factor (`50/fps`) is used to map between video and audio indices
- The `audio_feat_length` parameter (default `[2,2]`) controls how many frames to include before and after the current frame
- This creates a 5-frame window of audio features for each video frame

Sources: [src/models/whisper/audio2feature.py:32-34](), [src/models/whisper/audio2feature.py:60-61](), [src/models/whisper/audio2feature.py:84-85]()

## Integration with Animation Pipeline

The audio processing subsystem integrates with the animation pipeline in these key ways:

```mermaid
flowchart TD
    A["Audio File"] --> B["Audio2Feature"]
    B --> C["Feature Array"]
    C --> D["Feature Chunks"]
    
    E["Reference Image"] --> F["Animation Pipeline"]
    D --> F
    
    F --> G["Denoising UNet"]
    G --> H["Generated Video"]
    
    I["Final Output"] --> J["Video with Audio"]
    H --> I
    A --> I
```

**Diagram: Audio Integration with Animation Pipeline**

1. During pipeline initialization:
   - The audio processor is loaded using `load_audio_model()`
   - It's configured with the appropriate model path and device

2. During inference:
   - The audio file path is passed to the pipeline
   - The pipeline internally processes the audio using the configured audio processor
   - Extracted features guide the denoising UNet to generate appropriate facial movements

3. After video generation:
   - The original audio is added back to the generated video
   - This ensures perfect synchronization between the audio and animated facial movements

Sources: [infer_audio2vid.py:156-157](), [infer_audio2vid.py:225-239](), [infer_audio2vid.py:249-252]()

## Audio Processing Parameters

The following table lists the key parameters that control audio processing behavior:

| Parameter | Description | Default | Where Set |
|-----------|-------------|---------|-----------|
| `whisper_model_type` | Type of Whisper model to use | "tiny" | Constructor |
| `model_path` | Path to Whisper model checkpoint | "./models/whisper/tiny.pt" | Config file |
| `device` | Device to run the model on (CPU or CUDA) | "cuda" | Command line |
| `audio_feat_length` | Number of frames [before,after] to include | [2,2] | Pipeline method |
| `fps` | Video frames per second | 24 | Command line |
| `sample_rate` | Audio sample rate | 16000 | Command line |

Sources: [src/models/whisper/audio2feature.py:9-15](), [infer_audio2vid.py:66-67]()

## Summary

The audio processing subsystem in EchoMimic serves as the bridge between acoustic input and visual output. By leveraging the Whisper model's powerful audio embedding capabilities, it extracts meaningful features that can guide the facial animation process. The system handles the complexities of synchronization, temporal context, and feature dimensionality to provide the diffusion model with the right information to generate realistic, synchronized facial animations.

---

# Page: Face Detection and Processing

# Face Detection and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)
- [webgui.py](webgui.py)

</details>



## Overview

The Face Detection and Processing subsystem is a critical component of the EchoMimic audio-driven portrait animation framework. It is responsible for identifying faces in reference images, creating appropriate masks, and preparing image data for animation. This module ensures that the animation pipeline focuses on the facial region, resulting in more natural and realistic talking head videos.

This document covers the techniques and workflow used for face detection, face selection, mask creation, and image cropping in the EchoMimic system. For information on audio processing, see [Audio Processing](#2.2), and for information on animation pipelines, see [Pipelines](#3).

Sources: [infer_audio2vid.py:29-35](), [webgui.py:110-112]()

## Face Detection Architecture

### Face Detection Workflow

```mermaid
flowchart TD
    A["Input Reference Image"] --> B["MTCNN Face Detection"]
    B --> C{"Multiple Faces Detected?"}
    C -->|"Yes"| D["Select Largest Face with\nProbability > 0.8"]
    C -->|"No"| E["Use Entire Image"]
    D --> F["Create Face Mask"]
    E --> F
    F --> G["Crop and Pad Face Region"]
    G --> H["Resize to Target Dimensions"]
    H --> I["Create Face Mask Tensor"]
    I --> J["FaceLocator Model"]
    J --> K["Feed to Animation Pipeline"]
```

Sources: [infer_audio2vid.py:187-210](), [infer_audio2vid_pose.py:187-201](), [webgui.py:148-172]()

## Face Detection Components

### MTCNN Face Detector

EchoMimic uses the Multi-task Cascaded Convolutional Networks (MTCNN) algorithm for reliable face detection. MTCNN is a deep learning-based face detector that uses a cascade structure with three stages of convolutional networks to identify face regions and facial landmarks.

The MTCNN detector is configured with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| image_size | 320 | Size to which detected faces are aligned |
| margin | 0 | Margin around the face bounding box |
| min_face_size | 20 | Minimum size of faces to detect (in pixels) |
| thresholds | [0.6, 0.7, 0.7] | Detection confidence thresholds for the three stages |
| factor | 0.709 | Scale factor for creating image pyramid |
| post_process | True | Whether to apply post-processing to detections |

Sources: [infer_audio2vid.py:160-161](), [infer_audio2vid_pose.py:142-143](), [webgui.py:111-112]()

### Face Selection Algorithm

When multiple faces are detected in a reference image, the system selects the most appropriate face for animation using the `select_face` function. The selection process follows these steps:

1. Filter faces by detection confidence (probability > 0.8)
2. Sort the remaining faces by area (width × height)
3. Select the face with the largest area

```mermaid
flowchart LR
    subgraph "select_face"
        A["Input: Detected Bounding Boxes\nand Probabilities"] --> B["Filter Faces with\nProbability > 0.8"]
        B --> C["Sort Faces by Area\n(Width × Height)"]
        C --> D["Return Largest Face"]
    end
    D --> E["Output: Selected Face\nBounding Box (xyxy format)"]
```

Sources: [infer_audio2vid.py:74-87](), [infer_audio2vid_pose.py:58-69](), [webgui.py:127-139]()

## Face Mask Creation and Processing

### Face Mask Creation

Once a face is detected, the system creates a binary mask to specify the facial region for animation:

1. Initialize an empty mask (zeros) with the same dimensions as the input image
2. If no face is detected, set the entire mask to 255 (full image)
3. If a face is detected, set the facial region to 255, applying dilation based on the `facemask_dilation_ratio` parameter

The dilation ratio expands the mask beyond the detected face boundaries to ensure all relevant facial features are included in the animation.

Sources: [infer_audio2vid.py:197-210](), [webgui.py:149-161]()

### Face Cropping and Resizing

After creating the face mask, the system crops the face region from the original image:

1. Calculate padding values based on the `facecrop_dilation_ratio` parameter
2. Define a crop rectangle that encompasses the face region with padding
3. Crop both the original image and the face mask using this rectangle
4. Resize the cropped image and mask to the target dimensions (W×H)

The dilation ratio for cropping is typically larger than the mask dilation ratio to ensure adequate context around the face.

```mermaid
flowchart TD
    A["Face Detection\n(xyxy bounding box)"] --> B["Calculate Dilation Values\nbased on facecrop_dilation_ratio"]
    B --> C["Define Crop Rectangle\nwith Padding"]
    C --> D["Crop Image and Mask"]
    D --> E["Resize to Target Dimensions"]
    E --> F["Convert to PIL Image"]
    F --> G["Create Face Mask Tensor"]
```

Sources: [infer_audio2vid.py:213-223](), [infer_audio2vid_pose.py:196-203](), [webgui.py:163-173]()

## FaceLocator Model

### FaceLocator Architecture

The FaceLocator is a specialized model in EchoMimic that helps process and condition facial regions:

```mermaid
classDiagram
    class FaceLocator {
        +int in_channels
        +int conditioning_channels
        +tuple block_out_channels
        +forward(x, condition)
    }

    class Pipeline {
        +VAE vae
        +UNet2DConditionModel reference_unet
        +EchoUNet3DConditionModel denoising_unet
        +FaceLocator face_locator
    }

    Pipeline --> FaceLocator
```

The FaceLocator model has the following specifications:

| Parameter | Value | Description |
|-----------|-------|-------------|
| in_channels | 320 | Input channel dimension |
| conditioning_channels | 1 or 3 | Number of conditioning channels (1 for standard pipeline, 3 for pose pipeline) |
| block_out_channels | (16, 32, 96, 256) | Output channel dimensions for each block |

The FaceLocator model is initialized and loaded from a pre-trained checkpoint during pipeline setup:

Sources: [infer_audio2vid.py:150-154](), [infer_audio2vid_pose.py:131-134](), [webgui.py:104-105]()

## Pose-Based Face Processing

For pose-controlled animations (AudioPose2VideoPipeline), the system uses additional face processing techniques:

### Face Mesh Visualization

The pose-based pipeline utilizes the `FaceMeshVisualizer` to render facial landmarks:

1. Load pose data from pickle files containing facial keypoints
2. Use `FaceMeshVisualizer` to draw landmarks on a blank canvas at the target resolution
3. Convert the visualized landmarks to a tensor for processing
4. Stack the tensors to create a sequence of face pose representations

```mermaid
flowchart TD
    A["Load Pose Data (.pkl files)"] --> B["FaceMeshVisualizer.draw_landmarks"]
    B --> C["Convert to PIL Image"]
    C --> D["Convert to Tensor"]
    D --> E["Stack Tensors\ninto Sequence"]
    E --> F["Create Face Mask Tensor\nfor Animation"]
```

Sources: [infer_audio2vid_pose.py:136-215]()

## Integration with Animation Pipelines

The processed face data is integrated into the animation pipelines:

### Standard Pipeline (Audio2VideoPipeline)

The face detection and mask are used in the standard audio-to-video pipeline to:
1. Focus the animation on the face region
2. Provide spatial conditioning for the diffusion process
3. Guide the attention mechanism to preserve facial identity

### Pose-Controlled Pipeline (AudioPose2VideoPipeline)

In the pose-controlled pipeline, the face data is combined with pose information to:
1. Focus the animation on the face region
2. Control facial expressions and movements based on the provided pose data
3. Maintain temporal consistency across generated frames

Both pipelines utilize the FaceLocator model to process face data and integrate it with audio features for synchronized audio-driven animation.

Sources: [infer_audio2vid.py:168-175](), [infer_audio2vid_pose.py:150-157]()

## Configuration Parameters

The face detection and processing system accepts several configuration parameters that affect its behavior:

| Parameter | Default | Description |
|-----------|---------|-------------|
| facemask_dilation_ratio | 0.1 | Controls how much the face mask is dilated beyond the detected face boundaries |
| facecrop_dilation_ratio | 0.5 | Controls how much padding is added when cropping the face region |
| width | 512 | Target width for the cropped and resized face image |
| height | 512 | Target height for the cropped and resized face image |
| crop_face | 1 | Whether to crop the face region (only in pose pipeline) |

These parameters can be specified via command-line arguments or through the web GUI interface, allowing users to fine-tune the face detection and processing to suit their specific needs.

Sources: [infer_audio2vid.py:53-59](), [infer_audio2vid_pose.py:41-43](), [webgui.py:219-220]()

---

# Page: Pipelines

# Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)

</details>



## Overview

This document details the various pipeline implementations in the EchoMimic system that handle audio-driven portrait animation generation. These pipelines serve as the central orchestration components that coordinate the different models and processing steps required to generate realistic talking-face videos from reference images and audio inputs.

EchoMimic offers four primary pipeline variants:
- Standard Audio-to-Video Pipeline
- Pose-controlled Audio-to-Video Pipeline
- Accelerated Audio-to-Video Pipeline
- Accelerated Pose-controlled Audio-to-Video Pipeline

For information about the core components used by these pipelines, see [Core Components](#2.1).

Sources: [README.md:35-36](), [README.md:167-170]()

## Pipeline Architecture

The pipelines in EchoMimic share a common architecture pattern but differ in their specific inputs, processing steps, and configurations. Each pipeline coordinates multiple specialized models to transform reference images and audio inputs into animated video outputs.

```mermaid
flowchart TD
    subgraph "Pipeline Input"
        refImg["Reference Image"]
        audio["Audio File"]
        faceMask["Face Mask"]
        poseData["Pose Data (optional)"]
    end

    subgraph "Pipeline Components"
        vae["VAE (AutoencoderKL)"]
        refUnet["Reference UNet (UNet2DConditionModel)"]
        denoisingUnet["Denoising UNet (EchoUNet3DConditionModel)"]
        audioGuider["Audio Guider (WhisperModel)"]
        faceLocator["Face Locator"]
        scheduler["Scheduler (DDIMScheduler)"]
    end

    subgraph "Pipeline Process"
        encoderProcess["1. Encode Reference Image"]
        refUnetProcess["2. Generate Reference Embeddings"]
        audioProcess["3. Extract Audio Features"]
        poseProcess["4. Process Pose Data (if available)"]
        denoisingProcess["5. Iterative Denoising"]
        decoderProcess["6. Decode to Video Frames"]
    end

    subgraph "Pipeline Output"
        videoOutput["Generated Video"]
    end

    refImg --> encoderProcess
    audio --> audioProcess
    faceMask --> refUnetProcess
    poseData --> poseProcess

    encoderProcess --> refUnetProcess
    refUnetProcess & audioProcess & poseProcess --> denoisingProcess
    denoisingProcess --> decoderProcess
    decoderProcess --> videoOutput

    vae <--> encoderProcess
    vae <--> decoderProcess
    refUnet <--> refUnetProcess
    denoisingUnet <--> denoisingProcess
    audioGuider <--> audioProcess
    faceLocator <--> refUnetProcess
    scheduler <--> denoisingProcess
```

Sources: [infer_audio2vid.py:168-176](), [infer_audio2vid_pose.py:150-157]()

## Pipeline Classes

The EchoMimic system implements different pipeline classes to handle various types of portrait animation tasks:

```mermaid
classDiagram
    class DiffusionPipeline {
        <<abstract>>
        +__call__()
    }
    
    class Audio2VideoPipeline {
        +vae: AutoencoderKL
        +reference_unet: UNet2DConditionModel
        +denoising_unet: EchoUNet3DConditionModel
        +audio_guider: WhisperModel
        +face_locator: FaceLocator
        +scheduler: DDIMScheduler
        +__call__(ref_image, audio_path, face_mask, width, height, max_frames, num_steps, guidance_scale, generator, audio_sample_rate, context_frames, fps, context_overlap)
        +prepare_latents()
        +decode_latents()
    }
    
    class AudioPose2VideoPipeline {
        +vae: AutoencoderKL
        +reference_unet: UNet2DConditionModel
        +denoising_unet: EchoUNet3DConditionModel
        +audio_guider: WhisperModel
        +face_locator: FaceLocator
        +scheduler: DDIMScheduler
        +__call__(ref_image, audio_path, face_mask_tensor, width, height, max_frames, num_steps, guidance_scale, generator, audio_sample_rate, context_frames, fps, context_overlap)
        +prepare_latents()
        +decode_latents()
    }
    
    DiffusionPipeline <|-- Audio2VideoPipeline
    DiffusionPipeline <|-- AudioPose2VideoPipeline
```

Sources: [src/pipelines/pipeline_echo_mimic.py](), [src/pipelines/pipeline_echo_mimic_pose.py]()

## Audio2VideoPipeline

The `Audio2VideoPipeline` is the standard pipeline for generating talking face videos from a reference image and audio input. It does not include pose control and focuses on lip synchronization and natural facial movements based solely on the audio features.

### Key Features
- Takes a reference image, audio file path, and face mask as primary inputs
- Processes audio into feature representations using the Whisper model
- Uses a context window approach for processing longer videos
- Generates realistic talking face videos synchronized with the audio input

### Workflow

```mermaid
sequenceDiagram
    participant A as "User Input"
    participant B as "Audio2VideoPipeline"
    participant C as "VAE"
    participant D as "Reference UNet"
    participant E as "Audio Guider"
    participant F as "Denoising UNet"
    participant G as "Scheduler"
    participant H as "Face Locator"
    
    A->>B: ref_image, audio_path, face_mask
    B->>E: Process audio into features
    B->>C: Encode reference image
    C->>B: Return latent representation
    B->>H: Process face mask
    H->>B: Return processed face mask
    B->>D: Generate reference embeddings
    D->>B: Return reference attention
    
    loop For each context window
        B->>B: Initialize noise
        loop For each denoising step
            B->>G: Get noise prediction
            G->>B: Return updated noise
            B->>F: Perform denoising step
            F->>B: Return updated latents
        end
    end
    
    B->>C: Decode final latents
    C->>B: Return video frames
    B->>A: Return generated video
```

Sources: [infer_audio2vid.py:225-239]()

## AudioPose2VideoPipeline

The `AudioPose2VideoPipeline` extends the functionality of the standard pipeline by adding pose control capabilities. This allows for more precise control over facial expressions and movements using predefined pose data in addition to audio input.

### Key Features
- Takes reference image, audio file path, face mask tensor, and pose data as inputs
- Combines audio features with pose information for more controllable facial animations
- Supports landmark-driven facial expressions
- Can generate videos with specific head movements and expressions

### Workflow

```mermaid
sequenceDiagram
    participant A as "User Input"
    participant B as "AudioPose2VideoPipeline"
    participant C as "VAE"
    participant D as "Reference UNet"
    participant E as "Audio Guider"
    participant F as "Denoising UNet"
    participant G as "Scheduler"
    participant H as "Face Locator"
    
    A->>B: ref_image, audio_path, face_mask_tensor, pose_data
    B->>E: Process audio into features
    B->>C: Encode reference image
    C->>B: Return latent representation
    B->>H: Process face mask and pose data
    H->>B: Return processed face mask with pose
    B->>D: Generate reference embeddings
    D->>B: Return reference attention
    
    loop For each context window
        B->>B: Initialize noise
        B->>B: Incorporate pose data
        loop For each denoising step
            B->>G: Get noise prediction
            G->>B: Return updated noise
            B->>F: Perform denoising step with pose conditioning
            F->>B: Return updated latents
        end
    end
    
    B->>C: Decode final latents
    C->>B: Return video frames
    B->>A: Return generated video
```

Sources: [infer_audio2vid_pose.py:218-232]()

## Accelerated Pipelines

The accelerated versions of both pipelines provide significantly faster inference (approximately 10x speedup) while maintaining reasonable quality. These are particularly useful for longer videos or real-time applications.

### Key Differences from Standard Pipelines
- Optimized model architectures for faster processing
- Different configuration parameters for the denoising process
- Reduced computational overhead without significant quality loss
- Processing time reduced from ~7 minutes to ~50 seconds for 240 frames on V100 GPU

```mermaid
graph TD
    subgraph "Standard Pipelines"
        A1["Audio2VideoPipeline"]
        A2["AudioPose2VideoPipeline"]
    end
    
    subgraph "Accelerated Pipelines"
        B1["Audio2VideoPipeline (Accelerated)"]
        B2["AudioPose2VideoPipeline (Accelerated)"]
    end
    
    A1 -->|"Optimized For Speed"| B1
    A2 -->|"Optimized For Speed"| B2
    
    subgraph "Performance Comparison"
        C1["Standard: ~7 mins / 240 frames"]
        C2["Accelerated: ~50 secs / 240 frames"]
    end
```

Sources: [README.md:35-36](), [README.md:165-168]()

## Pipeline Usage

The pipelines can be accessed through various interfaces in the EchoMimic system:

1. **Direct Script Invocation**
   - `infer_audio2vid.py` for standard audio-to-video generation
   - `infer_audio2vid_pose.py` for pose-controlled audio-to-video generation
   - `infer_audio2vid_acc.py` for accelerated audio-to-video generation
   - `infer_audio2vid_pose_acc.py` for accelerated pose-controlled audio-to-video generation

2. **Web GUI Interface**
   - `webgui.py` provides a browser-based interface for using the pipelines

3. **ComfyUI Integration**
   - Custom nodes for integration with the ComfyUI framework

### Common Pipeline Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `ref_image` | Reference image (PIL.Image) | Required |
| `audio_path` | Path to audio file | Required |
| `face_mask` | Mask indicating face region | Required |
| `width` | Output video width | 512 |
| `height` | Output video height | 512 |
| `max_frames` | Maximum number of frames to generate | 1200 or 240 |
| `num_steps` | Number of denoising steps | 30 |
| `guidance_scale` | Controls adherence to conditions (CFG) | 2.5 |
| `generator` | Random seed generator | Random |
| `audio_sample_rate` | Audio sample rate | 16000 |
| `context_frames` | Number of frames per context window | 12 |
| `context_overlap` | Number of overlapping frames between contexts | 3 |
| `fps` | Output video frames per second | 24 |

Sources: [infer_audio2vid.py:51-72](), [infer_audio2vid_pose.py:34-56]()

## Context Window Processing

Both pipelines implement a context window approach to handle longer videos efficiently while maintaining temporal coherence:

```mermaid
flowchart LR
    subgraph "Video Timeline"
        frame1["Frame 1"] --> frame2["Frame 2"] --> frame3["..."] --> frameN["Frame N"]
    end
    
    subgraph "Context Windows"
        window1["Window 1 (Frames 1-12)"]
        window2["Window 2 (Frames 10-21)"]
        window3["Window 3 (Frames 19-30)"]
        window4["..."]
    end
    
    subgraph "Overlap Strategy"
        overlap12["Overlap (Frames 10-12)"]
        overlap23["Overlap (Frames 19-21)"]
    end
    
    window1 --> window2 --> window3 --> window4
    window1 & window2 --- overlap12
    window2 & window3 --- overlap23
```

The key parameters controlling this behavior are:
- `context_frames`: Number of frames processed in each window (default: 12)
- `context_overlap`: Number of overlapping frames between windows (default: 3)

Sources: [infer_audio2vid.py:61-62](), [infer_audio2vid_pose.py:45-46]()

## Implementation Details

### Pipeline Creation and Component Integration

The pipelines are created by initializing the components and passing them to the pipeline constructor:

```python
pipe = Audio2VideoPipeline(
    vae=vae,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    audio_guider=audio_processor,
    face_locator=face_locator,
    scheduler=scheduler,
)
```

For the pose-controlled pipeline:

```python
pipe = AudioPose2VideoPipeline(
    vae=vae,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    audio_guider=audio_processor,
    face_locator=face_locator,
    scheduler=scheduler,
)
```

Sources: [infer_audio2vid.py:168-176](), [infer_audio2vid_pose.py:150-157]()

## Conclusion

The pipelines in EchoMimic provide a flexible and modular approach to audio-driven portrait animation, supporting various use cases from simple audio synchronization to pose-controlled facial animation. The system's design allows for both high-quality results and accelerated inference options, making it adaptable to different requirements and computational constraints.

---

# Page: Audio2VideoPipeline

# Audio2VideoPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer_audio2vid.py](infer_audio2vid.py)
- [src/pipelines/pipeline_echo_mimic.py](src/pipelines/pipeline_echo_mimic.py)
- [src/pipelines/pipeline_echo_mimic_acc.py](src/pipelines/pipeline_echo_mimic_acc.py)

</details>



## Purpose and Scope

The `Audio2VideoPipeline` is the core inference pipeline in EchoMimic that generates realistic talking face videos from a reference image and audio input. This pipeline focuses on converting audio speech into synchronized facial movements without requiring pose control. For the pose-controlled variant, see [AudioPose2VideoPipeline](#3.2).

Sources: [src/pipelines/pipeline_echo_mimic.py:43-45]()

## Overview

The `Audio2VideoPipeline` employs a diffusion-based approach to progressively transform a noise latent into a coherent video, guided by audio features and a reference image. It uses context window processing to manage memory constraints while maintaining temporal coherence across the generated video.

```mermaid
flowchart TB
    subgraph "Audio2VideoPipeline"
        direction TB
        RefImg["Reference Image"] --> RefProc["Reference Processing"]
        Audio["Audio File"] --> AudioProc["Audio Feature Extraction"]
        FaceMask["Face Mask"] --> FaceProc["Face Locator"]
        
        RefProc --> RefLatent["Reference Latents"]
        AudioProc --> AudioFeatures["Audio Features"]
        FaceProc --> FaceTensor["Face Location Tensor"]
        
        Init["Initialize Noise Latents"] --> DiffusionLoop["Diffusion Loop"]
        
        RefLatent --> ReferenceControlWriter["Reference Attention Control\n(Writer Mode)"]
        ReferenceControlWriter --> ReferenceControlReader["Reference Attention Control\n(Reader Mode)"]
        
        AudioFeatures & FaceTensor & ReferenceControlReader --> DiffusionLoop
        
        DiffusionLoop --> FinalLatents["Final Latents"]
        FinalLatents --> Decoder["VAE Decoder"]
        Decoder --> VideoFrames["Video Frames"]
        VideoFrames & Audio --> FinalVideo["Final Video"]
    end
```

Sources: [src/pipelines/pipeline_echo_mimic.py:338-551]()

## Core Components

The pipeline integrates multiple specialized models to achieve high-quality speech-driven facial animation:

```mermaid
classDiagram
    class Audio2VideoPipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +face_locator
        +scheduler
        +__call__(ref_image, audio_path, face_mask_tensor, ...)
        +decode_latents(latents)
        +prepare_latents(batch_size, ...)
    }
    
    class VAE {
        +encode(image)
        +decode(latents)
    }
    
    class ReferenceUNet {
        +forward(latents, timestep, encoder_hidden_states)
    }
    
    class DenoisingUNet {
        +forward(latents, timestep, encoder_hidden_states, audio_cond_fea, face_musk_fea)
    }
    
    class AudioGuider {
        +audio2feat(audio_path)
        +feature2chunks(feature_array, fps)
    }
    
    class FaceLocator {
        +forward(face_mask_tensor)
    }
    
    class DiffusionScheduler {
        +set_timesteps(num_inference_steps)
        +step(model_output, timestep, sample)
        +scale_model_input(sample, timestep)
    }
    
    class ReferenceAttentionControl {
        +mode
        +update(reference_control)
        +clear()
    }
    
    Audio2VideoPipeline --> VAE
    Audio2VideoPipeline --> ReferenceUNet
    Audio2VideoPipeline --> DenoisingUNet
    Audio2VideoPipeline --> AudioGuider
    Audio2VideoPipeline --> FaceLocator
    Audio2VideoPipeline --> DiffusionScheduler
    Audio2VideoPipeline --> ReferenceAttentionControl
```

Sources: [src/pipelines/pipeline_echo_mimic.py:46-77]()

### Key Components in Detail

1. **Variational Autoencoder (VAE)**
   - Encodes the reference image into latent space
   - Decodes generated latents back into pixel space for the final video frames
   - Uses a scale factor of 2 raised to the power of (number of downsampling blocks - 1)

2. **Reference UNet**
   - Processes the reference image latent to extract key features
   - Used in the first step of the diffusion process
   - Employs attention mechanisms to provide style guidance

3. **Denoising UNet**
   - Core model for the iterative denoising process
   - Includes temporal attention mechanisms to maintain consistency across frames
   - Accepts audio features and face mask features as conditioning inputs

4. **Audio Guider**
   - Processes audio files to extract speech features
   - Converts raw audio into feature representations that guide facial movements
   - Based on the Whisper model for high-quality speech understanding

5. **Face Locator**
   - Processes face masks to generate conditioning tensors
   - Helps focus the generation on important facial regions
   - Ensures the generated video maintains the identity from the reference image

6. **Diffusion Scheduler**
   - Controls the noise schedule for the diffusion process
   - Typically uses the DDIM scheduler for deterministic, high-quality results
   - Manages the transformation from noise to the final video latents

7. **Reference Attention Control**
   - Transfers attention features from the reference UNet to the denoising UNet
   - Maintains style consistency between the reference image and generated frames
   - Uses "write" mode for the reference UNet and "read" mode for the denoising UNet

Sources: [src/pipelines/pipeline_echo_mimic.py:46-83](), [src/pipelines/pipeline_echo_mimic.py:380-393]()

## Pipeline Workflow

### Initialization and Input Processing

The pipeline begins by processing the inputs and initializing the necessary components:

```mermaid
flowchart TB
    subgraph "Input Processing"
        RefImg["Reference Image"] --> RefPreproc["Preprocess Image"]
        RefPreproc --> RefEncode["VAE Encoding"]
        RefEncode --> RefLatents["Reference Latents"]
        
        Audio["Audio File"] --> AudioProcess["Audio Feature Extraction"]
        AudioProcess --> AudioChunks["Audio Feature Chunks"]
        
        FaceMask["Face Mask Tensor"] --> FaceLocator["Face Locator"]
        FaceLocator --> FaceMaskFeatures["Face Location Features"]
    end
    
    subgraph "Initialization"
        InitNoise["Initialize Random Noise"]
        SetupScheduler["Configure Diffusion Scheduler"]
        PrepareAttentionControl["Setup Reference Attention Control"]
    end
    
    AudioChunks --> PrepareContext["Prepare Context Windows"]
    RefLatents & FaceMaskFeatures & PrepareContext --> DiffusionProcess["Diffusion Process"]
```

Sources: [src/pipelines/pipeline_echo_mimic.py:370-453](), [infer_audio2vid.py:108-158]()

### Diffusion Process

The core of the pipeline is the diffusion process, which iteratively refines the latent representation:

```mermaid
flowchart TD
    Start["Start Diffusion Loop"] --> Loop["For each timestep t"]
    
    subgraph "For each context window"
        GetContext["Get context frames"] --> InputPrep["Prepare model input"]
        InputPrep --> Scale["Scale input according to scheduler"]
        Scale --> Forward["Forward pass through denoising UNet"]
        Forward --> CombineOutputs["Combine predictions for all frames"]
    end
    
    Loop --> GetContext
    CombineOutputs --> CFG["Apply classifier-free guidance"]
    CFG --> SchedulerStep["Apply scheduler step"]
    SchedulerStep --> NextIter["Next iteration or end"]
    
    NextIter --> |"All steps complete"| FinalLatents["Final latent representation"]
    NextIter --> |"More steps"| Loop
    
    FinalLatents --> Decode["Decode latents to pixel space"]
    Decode --> VideoFrames["Final video frames"]
```

Sources: [src/pipelines/pipeline_echo_mimic.py:454-542]()

### Context Window Processing

A key aspect of the pipeline is how it processes videos in manageable chunks:

```mermaid
flowchart LR
    subgraph "Context Window Strategy"
        direction TB
        Scheduler["Context Scheduler"] --> Windows["Context Windows"]
        Windows --> |"Process in Batches"| BatchProc["Context Batch Processing"]
        BatchProc --> Overlap["Overlapping Frames"]
        
        Overlap --> |"Ensures Temporal Coherence"| Output["Coherent Video"]
    end
    
    subgraph "Parameters"
        direction TB
        CF["context_frames: Number of frames per window"]
        CO["context_overlap: Overlapping frames between windows"]
        CS["context_stride: Frame stride within windows"]
        CB["context_batch_size: Windows processed in parallel"]
    end
    
    Parameters["Pipeline Parameters"] --> CF & CO & CS & CB
    CF & CO & CS & CB --> Scheduler
```

Sources: [src/pipelines/pipeline_echo_mimic.py:437-449](), [infer_audio2vid.py:61-62]()

## Key Parameters

The `Audio2VideoPipeline` accepts numerous parameters to control the generation process:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `ref_image` | `PIL.Image` | Reference image for face identity | - |
| `audio_path` | `str` | Path to the audio file | - |
| `face_mask_tensor` | `torch.Tensor` | Tensor indicating face region | - |
| `width` | `int` | Output video width | 512 |
| `height` | `int` | Output video height | 512 |
| `video_length` | `int` | Number of frames to generate | Depends on audio length |
| `num_inference_steps` | `int` | Number of diffusion steps | 30 |
| `guidance_scale` | `float` | Strength of classifier-free guidance | 2.5 |
| `context_frames` | `int` | Number of frames in each context window | 12 |
| `context_overlap` | `int` | Number of overlapping frames between windows | 3 |
| `fps` | `int` | Frames per second of output video | 24 |

Sources: [src/pipelines/pipeline_echo_mimic.py:338-365](), [infer_audio2vid.py:51-68]()

## Usage Example

Here's how the pipeline is typically used in the inference script:

1. Load the necessary models:
   - VAE
   - Reference UNet
   - Denoising UNet
   - Face Locator
   - Audio Processor

2. Initialize the pipeline:
```python
pipe = Audio2VideoPipeline(
    vae=vae,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    audio_guider=audio_processor,
    face_locator=face_locator,
    scheduler=scheduler,
)
```

3. Prepare the face mask from the reference image
4. Run the pipeline:
```python
video = pipe(
    ref_image_pil,  # reference image as PIL Image
    audio_path,     # path to audio file
    face_mask_tensor,  # face mask tensor
    width, height,  # dimensions
    video_length,   # number of frames
    steps,          # diffusion steps
    cfg,            # classifier-free guidance scale
    generator=generator,
    audio_sample_rate=sample_rate,
    context_frames=context_frames,
    fps=fps,
    context_overlap=context_overlap
)
```

5. Save the result with audio:
```python
# Save video
save_videos_grid(video.videos, output_path, fps=fps)

# Add audio to video
video_clip = VideoFileClip(output_path)
audio_clip = AudioFileClip(audio_path)
video_clip = video_clip.set_audio(audio_clip)
video_clip.write_videofile(output_path_with_audio)
```

Sources: [infer_audio2vid.py:168-253]()

## Technical Implementation Details

### Latent Preparation and Handling

The pipeline uses several methods to prepare and manipulate latents:

1. `prepare_latents`: Creates initial random noise latents
   - Shapes the latents according to batch size, channels, video length, and dimensions
   - Applies the scheduler's initial noise sigma

2. `decode_latents`: Converts latents back to pixel space
   - Processes each frame individually through the VAE decoder
   - Scales and clamps values to the proper image range

3. `interpolate_latents`: Optionally interpolates between frames for smoother videos
   - Creates intermediate frames between existing ones
   - Uses either linear or spherical interpolation methods

Sources: [src/pipelines/pipeline_echo_mimic.py:115-127](), [src/pipelines/pipeline_echo_mimic.py:150-182](), [src/pipelines/pipeline_echo_mimic.py:292-336]()

### Reference Attention Control

The pipeline employs a specialized attention control mechanism to maintain consistency with the reference image:

```mermaid
sequenceDiagram
    participant RI as Reference Image
    participant RU as Reference UNet
    participant RAC as Reference Attention Control
    participant DU as Denoising UNet
    
    RI->>RU: Process reference image (t=0)
    RU->>RAC: Store attention features (write mode)
    RAC->>DU: Transfer attention features (read mode)
    
    loop For each timestep
        DU->>DU: Use attention features during denoising
    end
```

Sources: [src/pipelines/pipeline_echo_mimic.py:380-393](), [src/pipelines/pipeline_echo_mimic.py:470-477]()

### Audio Feature Processing

The audio guider extracts and formats audio features for conditioning:

```mermaid
flowchart TB
    Audio["Audio File"] --> Whisper["Whisper Model Processing"]
    Whisper --> Features["Raw Audio Features"]
    Features --> Chunking["Feature to Chunks Conversion"]
    Chunking --> FPS["Format According to FPS"]
    FPS --> Final["Final Audio Feature Tensor"]
    
    Final --> |"For each context window"| ContextFeatures["Context-specific Audio Features"]
    ContextFeatures --> DenoiseUNet["Input to Denoising UNet"]
```

Sources: [src/pipelines/pipeline_echo_mimic.py:395-407](), [infer_audio2vid.py:157]()

## Performance and Accelerated Version

For improved performance, an accelerated version of this pipeline (`pipeline_echo_mimic_acc.py`) is available. The accelerated pipeline follows the same workflow but uses specialized step functions to speed up inference. Key differences include:

- Uses pseudo-velocity calculations for more efficient diffusion steps
- Implements alpha-based value transformations for the diffusion process
- Maintains the same interface and parameters as the standard pipeline

For details on the accelerated pipeline, see [Accelerated Pipelines](#3.3).

Sources: [src/pipelines/pipeline_echo_mimic_acc.py:517-519]()

## Relation to Other Components

The `Audio2VideoPipeline` integrates with other EchoMimic components:

```mermaid
flowchart TB
    subgraph "EchoMimic System"
        A2V["Audio2VideoPipeline"]
        AP2V["AudioPose2VideoPipeline"]
        A2VA["Audio2VideoPipeline (Accelerated)"]
        AP2VA["AudioPose2VideoPipeline (Accelerated)"]
        
        CLI["Command Line Interface"]
        WebUI["Web GUI"]
        
        CoreModels["Core Models"]
        VAE["VAE"] 
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        FaceLocator["Face Locator"]
        AudioProcessor["Audio Processor"]
        
        CoreModels --- VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProcessor
        
        VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProcessor --> A2V
        VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProcessor --> AP2V
        VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProcessor --> A2VA
        VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProcessor --> AP2VA
        
        CLI --> A2V
        CLI --> AP2V
        CLI --> A2VA
        CLI --> AP2VA
        
        WebUI --> A2V
        WebUI --> AP2V
    end
```

Sources: [infer_audio2vid.py:168-176]()

---

# Page: AudioPose2VideoPipeline

# AudioPose2VideoPipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)
- [infer_audio2vid_pose_acc.py](infer_audio2vid_pose_acc.py)
- [src/pipelines/pipeline_echo_mimic_pose.py](src/pipelines/pipeline_echo_mimic_pose.py)
- [src/pipelines/pipeline_echo_mimic_pose_acc.py](src/pipelines/pipeline_echo_mimic_pose_acc.py)

</details>



## Overview

The AudioPose2VideoPipeline is a specialized diffusion-based pipeline in EchoMimic that generates realistic talking head videos synchronized with audio input while also allowing control over the head pose and facial expressions. Unlike the standard [Audio2VideoPipeline](#3.1), which only uses audio to drive facial motion, this pipeline incorporates additional pose control through facial landmarks, enabling more precise control over the generated video's movements.

This page documents the structure, components, and usage of the AudioPose2VideoPipeline, as well as its integration within the broader EchoMimic system.

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:35-36](), [src/pipelines/pipeline_echo_mimic_pose.py:370-593]()

## Pipeline Architecture

The AudioPose2VideoPipeline extends the DiffusionPipeline class and integrates several specialized components to enable audio-driven, pose-controlled face animation.

```mermaid
classDiagram
    class DiffusionPipeline {
        <<abstract>>
        +__call__()
    }
    
    class AudioPose2VideoPipelineOutput {
        +videos: Union[torch.Tensor, np.ndarray]
    }
    
    class AudioPose2VideoPipeline {
        +vae: AutoencoderKL
        +reference_unet: UNet2DConditionModel
        +denoising_unet: EchoUNet3DConditionModel
        +audio_guider: AudioFeatureExtractor
        +face_locator: FaceLocator
        +scheduler: DDIMScheduler
        +__init__(vae, reference_unet, denoising_unet, audio_guider, face_locator, scheduler)
        +__call__(ref_image, audio_path, face_mask_tensor, width, height, video_length, num_inference_steps, guidance_scale)
        +decode_latents(latents)
        +prepare_latents(batch_size, num_channels_latents, width, height, video_length, dtype, device, generator, context_frame_length)
        +interpolate_latents(latents, interpolation_factor, device)
    }
    
    class ReferenceAttentionControl {
        +mode: String
        +fusion_blocks: String
        +update()
        +clear()
    }
    
    DiffusionPipeline <|-- AudioPose2VideoPipeline
    AudioPose2VideoPipeline ..> AudioPose2VideoPipelineOutput: "returns"
    AudioPose2VideoPipeline --> ReferenceAttentionControl: "uses"
```

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:38-76](), [src/pipelines/pipeline_echo_mimic_pose.py:30-33]()

## Key Components

The pipeline integrates the following components:

| Component | Type | Purpose |
|-----------|------|---------|
| `vae` | AutoencoderKL | Encodes reference images to latent space and decodes generated latents to pixels |
| `reference_unet` | UNet2DConditionModel | Processes the reference image to extract identity features |
| `denoising_unet` | EchoUNet3DConditionModel | Performs the diffusion process to generate video frames |
| `audio_guider` | AudioFeatureExtractor | Extracts features from input audio using Whisper model |
| `face_locator` | FaceLocator | Processes facial landmark visualizations to extract pose features |
| `scheduler` | DDIMScheduler | Controls the diffusion sampling process |

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:38-76]()

## Data Flow

The following diagram illustrates the data flow through the AudioPose2VideoPipeline during the generation process:

```mermaid
flowchart TD
    A["Reference Image"] --> B["VAE Encoder"]
    B --> C["Latent Reference"]
    C --> D["Reference UNet"]
    D --> E["Attention Control Writer"]
    
    F["Audio File"] --> G["Audio Guider"]
    G --> H["Audio Features"]
    
    I["Pose Landmarks"] --> J["Face Mesh Visualizer"]
    J --> K["Face Mask Tensor"]
    K --> L["Face Locator"]
    L --> M["Pose Features"]
    
    N["Random Noise"] --> O["Initial Latents"]
    
    E --> P["Attention Control Reader"]
    H --> Q["Denoising UNet"]
    M --> Q
    O --> Q
    P --> Q
    
    Q --> R["Updated Latents"]
    R --> S["Diffusion Loop"]
    S --> T["Final Latents"]
    T --> U["VAE Decoder"]
    U --> V["Generated Video"]
```

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:376-593]()

## Inference Process

The pipeline's `__call__` method handles the core generation process, which can be broken down into the following steps:

1. **Initialization and Input Processing**:
   - Prepare the diffusion scheduler and timesteps
   - Set up attention control mechanisms for reference image
   - Process the audio file to extract features using Whisper model
   - Process the face mask tensor using face_locator to extract pose features
   - Encode the reference image to latent space

2. **Context Scheduling**:
   - The pipeline uses a context window approach to handle long videos
   - Creates a queue of frame contexts to process
   - The context frames are determined based on the `context_frames`, `context_stride`, and `context_overlap` parameters

3. **Diffusion Process**:
   - Iterates through each timestep in the diffusion process
   - For each timestep, processes batches of context frames
   - Applies classifier-free guidance if guidance_scale > 1.0
   - Incrementally denoises the latent representation

4. **Post-Processing**:
   - Optionally interpolates between frames for smoother results
   - Decodes the final latents to video frames using the VAE
   - Returns the generated video in the requested format

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:376-593]()

## Pose Control Mechanism

The pipeline accepts facial landmarks as pose control inputs. These landmarks are visualized as a tensor with shape `[batch_size, channels, frames, height, width]` and processed by the face_locator to extract features that guide the generation process.

```mermaid
flowchart TB
    subgraph "Pose Processing"
        A1["Facial Landmarks (.pkl files)"] --> B1["FaceMeshVisualizer"]
        B1 --> C1["Face Mask Tensor"]
        C1 --> D1["Face Locator"]
        D1 --> E1["Pose Features"]
    end

    subgraph "Generation Process"
        A2["Audio Features"] --> C2
        B2["Reference Features"] --> C2
        E1 --> C2["Denoising UNet"]
        C2 --> D2["Generated Video Frames"]
    end

    style A1 stroke-width:2px
    style E1 stroke-width:2px
```

Sources: [infer_audio2vid_pose.py:205-253](), [src/pipelines/pipeline_echo_mimic_pose.py:459]()

## Integration with Motion Synchronization

The accelerated inference script (`infer_audio2vid_pose_acc.py`) includes motion synchronization functionality that can automatically align facial landmarks from a driving video to match the reference image, providing a more natural pose sequence:

1. Extract facial landmarks from the reference image
2. Extract facial landmarks from each frame of the driving video
3. Apply motion synchronization to adapt the driving video poses to the reference face
4. Save the synchronized landmarks for use in the pipeline

Sources: [infer_audio2vid_pose_acc.py:213-240]()

## Usage Parameters

The pipeline accepts several important parameters that control the generation process:

| Parameter | Type | Description |
|-----------|------|-------------|
| `ref_image` | PIL.Image | Reference image of the person to animate |
| `audio_path` | str | Path to the audio file that drives the speech |
| `face_mask_tensor` | torch.Tensor | Tensor containing pose information as facial landmarks |
| `width` / `height` | int | Output video dimensions |
| `video_length` | int | Number of frames to generate |
| `num_inference_steps` | int | Number of diffusion steps |
| `guidance_scale` | float | Controls classifier-free guidance strength |
| `context_frames` | int | Number of frames to process in each context window |
| `context_overlap` | int | Number of overlapping frames between contexts |
| `fps` | int | Frames per second of the output video |

Sources: [src/pipelines/pipeline_echo_mimic_pose.py:376-405]()

## Accelerated Variant

There is an accelerated version of the pipeline (`AudioPose2VideoPipeline` in `pipeline_echo_mimic_pose_acc.py`) that uses optimized techniques for faster inference while maintaining quality. The key differences include:

1. Uses pseudo-velocity calculations to optimize the diffusion process
2. Can be configured with fewer inference steps (typically 6 instead of 30)
3. Includes additional motion synchronization capabilities
4. Has an option to paste the generated face back onto the original image

Sources: [src/pipelines/pipeline_echo_mimic_pose_acc.py:552-555](), [infer_audio2vid_pose_acc.py:290-328]()

## Command-Line Usage

The pipeline can be used through two primary inference scripts:

1. **Standard Version**: `infer_audio2vid_pose.py`
2. **Accelerated Version**: `infer_audio2vid_pose_acc.py`

Both scripts accept similar arguments for controlling the generation process:

```
python infer_audio2vid_pose.py --config configs/prompts/animation_pose.yaml \
    -W 512 -H 512 -L 240 --seed 420 --crop_face 1 \
    --context_frames 12 --context_overlap 3 \
    --cfg 2.5 --steps 30 --fps 24
```

Sources: [infer_audio2vid_pose.py:34-56](), [infer_audio2vid_pose_acc.py:38-62]()

## Example Workflow

```mermaid
flowchart TD
    A["Load Reference Image"] --> B["Face Detection & Cropping"]
    C["Load Audio File"] --> D["Audio Feature Extraction"]
    E["Load Pose Data (.pkl)"] --> F["or Generate via Motion Sync"]
    F --> G["Face Mesh Visualization"]
    G --> H["Create Face Mask Tensor"]
    
    B --> I["Initialize Pipeline"]
    D --> I
    H --> I
    
    I --> J["Generate Video"]
    J --> K["Add Audio"]
    K --> L["Save Final Output"]
    
    subgraph "Optional Post-Processing"
        M["Paste Face Back to Original"]
    end
    
    L --> M
```

Sources: [infer_audio2vid_pose.py:72-246](), [infer_audio2vid_pose_acc.py:78-328]()

## Conclusion

The AudioPose2VideoPipeline extends EchoMimic's capabilities by allowing precise control over facial expressions and head movements through pose guidance, while still maintaining audio synchronization. This makes it suitable for applications requiring more specific animation control beyond what audio alone can provide, such as dubbing, virtual avatars, and creative content production.

For applications that only require audio-driven animation without pose control, refer to the simpler [Audio2VideoPipeline](#3.1). For information about faster inference techniques, see [Accelerated Pipelines](#3.3).

---

# Page: Accelerated Pipelines

# Accelerated Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer_audio2vid_acc.py](infer_audio2vid_acc.py)
- [infer_audio2vid_pose_acc.py](infer_audio2vid_pose_acc.py)

</details>



## Overview

The Accelerated Pipelines in EchoMimic provide optimized versions of the standard pipelines for faster video generation while maintaining output quality. These pipelines process videos in chunks with overlapping frames, reducing memory requirements and enabling generation of longer videos. This page documents the implementation, usage, and parameters of these accelerated alternatives.

For information about the standard non-accelerated pipelines, see [Audio2VideoPipeline](#3.1) and [AudioPose2VideoPipeline](#3.2).

Sources: [infer_audio2vid_acc.py:168-176](), [infer_audio2vid_pose_acc.py:156-165]()

## Architecture and Implementation

The accelerated pipelines maintain the same overall architecture as their standard counterparts but introduce a chunking mechanism to process videos in segments.

### Pipeline Variants

EchoMimic provides two accelerated pipeline variants:

1. **Audio2VideoPipeline (Accelerated)**: Generates talking face videos from a reference image and audio input
2. **AudioPose2VideoPipeline (Accelerated)**: Generates talking face videos with additional pose control

```mermaid
flowchart TD
    subgraph "Accelerated Pipeline Variants"
        AudioVidAcc["Audio2VideoPipeline (Accelerated)"]
        AudioPoseVidAcc["AudioPose2VideoPipeline (Accelerated)"]
    end
    
    subgraph "Core Components"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        FaceLocator["Face Locator"]
        AudioProc["Audio Processor"]
    end
    
    subgraph "Input Processing"
        ImgPrep["Reference Image Processing"]
        AudioFeat["Audio Feature Extraction"]
        PosePrep["Pose Data Processing"]
    end
    
    subgraph "Chunking Mechanism"
        ChunkProcess["Context Window Processing"]
        ChunkMerge["Chunk Merging"]
    end
    
    AudioVidAcc --> VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProc
    AudioPoseVidAcc --> VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProc
    
    ImgPrep & AudioFeat --> AudioVidAcc
    ImgPrep & AudioFeat & PosePrep --> AudioPoseVidAcc
    
    AudioVidAcc & AudioPoseVidAcc --> ChunkProcess
    ChunkProcess --> ChunkMerge
```

Sources: [infer_audio2vid_acc.py:168-176](), [infer_audio2vid_pose_acc.py:156-165]()

### Context Window Processing

The key innovation in the accelerated pipelines is the use of context windows that break down long video generation into manageable chunks.

```mermaid
flowchart LR
    subgraph "Context Window Processing"
        direction TB
        A["Long Audio Sequence"] --> B["Split into Chunks"]
        B --> C["Process Each Chunk"]
        C --> D["Merge with Overlap"]
        D --> E["Final Video"]
    end
    
    subgraph "Parameters"
        CF["context_frames"]
        CO["context_overlap"]
    end
    
    CF --> C
    CO --> D
```

The processing employs two key parameters:
- **context_frames**: Number of frames to process in each chunk (default: 12)
- **context_overlap**: Number of overlapping frames between consecutive chunks (default: 3)

These parameters let you control the trade-off between:
- Memory usage (lower context_frames = less memory)
- Processing speed (higher context_frames = fewer chunks to process)
- Temporal coherence (higher context_overlap = smoother transitions between chunks)

Sources: [infer_audio2vid_acc.py:61-62](), [infer_audio2vid_acc.py:236-238](), [infer_audio2vid_pose_acc.py:48-49](), [infer_audio2vid_pose_acc.py:268-270]()

## Audio2VideoPipeline (Accelerated)

The accelerated Audio2VideoPipeline processes an audio file and reference image to generate a synchronized talking face video.

### Implementation Details

The pipeline is found in `src.pipelines.pipeline_echo_mimic_acc` and follows this general workflow:

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "Audio2VideoPipeline"
    participant Models as "Models (VAE, UNet, etc.)"
    participant ChunkProcessor as "Chunk Processor"
    
    User->>Pipeline: Call with ref_image, audio_path, face_mask
    Pipeline->>Models: Initialize models
    Pipeline->>ChunkProcessor: Process in chunks (context_frames)
    loop For each chunk
        ChunkProcessor->>Models: Generate latents
        Models->>ChunkProcessor: Return chunk result
    end
    ChunkProcessor->>Pipeline: Merge chunks with overlap
    Pipeline->>User: Return final video
```

Sources: [infer_audio2vid_acc.py:225-239]()

### Key Parameters

The accelerated Audio2VideoPipeline accepts several parameters to control generation:

| Parameter | Default | Description |
|-----------|---------|-------------|
| context_frames | 12 | Number of frames to process in each chunk |
| context_overlap | 3 | Number of overlapping frames between chunks |
| steps | 6 | Number of denoising steps |
| cfg | 1.0 | Classifier-free guidance scale |
| sample_rate | 16000 | Audio sample rate |
| fps | 24 | Output video frame rate |

Sources: [infer_audio2vid_acc.py:225-239]()

## AudioPose2VideoPipeline (Accelerated)

The accelerated AudioPose2VideoPipeline extends the Audio2VideoPipeline with additional pose control capabilities.

### Implementation Details

This pipeline is defined in `src.pipelines.pipeline_echo_mimic_pose_acc` and extends the functionality with pose data processing:

```mermaid
flowchart TD
    Input["Inputs:
    - Reference Image
    - Audio File
    - Pose Data"]
    
    subgraph "AudioPose2VideoPipeline Processing"
        RefProc["Reference Image Processing"]
        AudioProc["Audio Feature Extraction"]
        PoseProc["Pose Feature Processing"]
        Chunk["Split into Chunks (context_frames)"]
        Denoise["Denoising UNet Process"]
        Merge["Merge Chunks (context_overlap)"]
        Decode["VAE Decoding"]
    end
    
    Output["Output: Synchronized Talking Head Video"]
    
    Input --> RefProc & AudioProc & PoseProc
    RefProc & AudioProc & PoseProc --> Chunk
    Chunk --> Denoise
    Denoise --> Merge
    Merge --> Decode
    Decode --> Output
```

Sources: [infer_audio2vid_pose_acc.py:257-271]()

### Pose Processing

The pipeline includes special handling for pose data:

1. Loading pose data from files (typically .pkl files)
2. Processing the pose data into tensor format
3. Visualizing pose landmarks using FaceMeshVisualizer

Additionally, it can perform motion synchronization to adapt pose data to match the reference face:

```mermaid
flowchart LR
    subgraph "Motion Synchronization"
        DriveVid["Driver Video"] --> LMK["Landmark Extraction"]
        LMK --> MSFn["motion_sync() Function"]
        RefImg["Reference Image"] --> RefLMK["Reference Landmarks"]
        RefLMK --> MSFn
        MSFn --> SyncPose["Synchronized Pose Data"]
    end
```

Sources: [infer_audio2vid_pose_acc.py:212-241]()

## Performance and Usage

### Performance Benefits

The accelerated pipelines offer significant improvements over standard pipelines:

| Metric | Standard Pipelines | Accelerated Pipelines |
|--------|-------------------|----------------------|
| Memory Usage | Higher (processes entire video) | Lower (processes chunks) |
| Maximum Video Duration | Limited by GPU memory | Can generate longer videos |
| Processing Speed | Slower for long videos | Faster for long videos |
| Temporal Coherence | May be better for short videos | Maintained through overlapping chunks |

### Usage Examples

To use the accelerated pipelines through the command line:

**For Audio2VideoPipeline:**
```bash
python infer_audio2vid_acc.py --config ./configs/prompts/animation_acc.yaml -W 512 -H 512 --context_frames 12 --context_overlap 3
```

**For AudioPose2VideoPipeline:**
```bash
python infer_audio2vid_pose_acc.py --config ./configs/prompts/animation_pose_acc.yaml -W 512 -H 512 --context_frames 12 --context_overlap 3
```

Sources: [infer_audio2vid_acc.py:51-72](), [infer_audio2vid_pose_acc.py:38-62]()

## Best Practices

### Recommendations

1. **Chunking Parameters:**
   - For higher quality: increase context_frames (12-24) and context_overlap (3-6)
   - For faster processing: decrease context_frames (8-12) and context_overlap (2-3)

2. **Memory Optimization:**
   - Adjust context_frames based on your GPU memory availability
   - Larger values generate better transitions but require more memory

3. **Quality Control:**
   - Use higher cfg (1.0-2.0) for stronger adherence to the audio
   - Increase steps (6-10) for potentially better quality at the cost of speed

4. **Face Detection and Cropping:**
   - Adjust facecrop_dilation_ratio (0.3-0.7) to control face crop area
   - For pose-controlled pipeline, ensure proper face detection for best results

Sources: [infer_audio2vid_acc.py:57-67](), [infer_audio2vid_pose_acc.py:44-56]()

## Relationship to Other Components

The accelerated pipelines interact with other EchoMimic components as shown below:

```mermaid
classDiagram
    class DiffusionPipeline {
        <<abstract>>
        +__call__()
    }
    
    class Audio2VideoPipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +face_locator
        +scheduler
        +__call__()
    }
    
    class AudioPose2VideoPipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +face_locator
        +scheduler
        +__call__()
    }
    
    class FaceLocator {
        +forward()
    }
    
    class AudioFeatureExtractor {
        +audio2feat()
        +feature2chunks()
    }
    
    class VAE {
        +encode()
        +decode()
    }
    
    class MotionUtils {
        +motion_sync()
    }
    
    DiffusionPipeline <|-- Audio2VideoPipeline
    DiffusionPipeline <|-- AudioPose2VideoPipeline
    
    Audio2VideoPipeline --> FaceLocator
    Audio2VideoPipeline --> AudioFeatureExtractor
    Audio2VideoPipeline --> VAE
    
    AudioPose2VideoPipeline --> FaceLocator
    AudioPose2VideoPipeline --> AudioFeatureExtractor
    AudioPose2VideoPipeline --> VAE
    AudioPose2VideoPipeline --> MotionUtils
```

Sources: [infer_audio2vid_acc.py:168-175](), [infer_audio2vid_pose_acc.py:156-165]()

## Configuration

The accelerated pipelines use specific configuration files:

- Audio2VideoPipeline: `configs/prompts/animation_acc.yaml`
- AudioPose2VideoPipeline: `configs/prompts/animation_pose_acc.yaml`

These configurations define model paths, test cases, and inference parameters specific to the accelerated pipelines.

Sources: [infer_audio2vid_acc.py:53](), [infer_audio2vid_pose_acc.py:40]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [webgui.py](webgui.py)

</details>



This document describes the different interfaces available for interacting with the EchoMimic audio-driven portrait animation system. It covers the command-line interface (CLI), web-based graphical user interface (Web GUI), and third-party integrations. For information about the underlying pipelines that these interfaces use, see [Pipelines](#3).

## Overview of Available Interfaces

EchoMimic provides three main ways to interact with the system:

1. **Command Line Interface (CLI)** - For users who prefer script-based operation with maximum control over parameters
2. **Web GUI (Gradio)** - For users who prefer a graphical interface for more intuitive operation
3. **ComfyUI Integration** - For users who want to integrate EchoMimic into ComfyUI workflows

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(infer_*.py scripts)"]
        WebGUI["Web GUI\n(webgui.py)"]
        ComfyUI["ComfyUI Integration\n(External Repository)"]
    end
    
    User --> CLI
    User --> WebGUI
    User --> ComfyUI
    
    subgraph "Inference Pipelines"
        A2V["Audio2VideoPipeline"]
        AP2V["AudioPose2VideoPipeline"]
        A2VA["Audio2VideoPipeline\n(Accelerated)"]
        AP2VA["AudioPose2VideoPipeline\n(Accelerated)"]
    end
    
    CLI --> A2V
    CLI --> AP2V
    CLI --> A2VA
    CLI --> AP2VA
    WebGUI --> A2V
    WebGUI --> AP2V
    ComfyUI --> A2V
    ComfyUI --> AP2V
    
    A2V & AP2V & A2VA & AP2VA --> Output["Generated Animation"]
```

Sources: [README.md:203-252]()

## Command Line Interface (CLI)

The command line interface consists of several Python scripts that serve as entry points for different animation tasks.

### Available CLI Scripts

| Script | Purpose | Config File |
|--------|---------|-------------|
| `infer_audio2vid.py` | Standard audio-driven animation | `configs/prompts/animation.yaml` |
| `infer_audio2vid_pose.py` | Audio + pose-driven animation | `configs/prompts/animation_pose.yaml` |
| `infer_audio2vid_acc.py` | Accelerated audio-driven animation | `configs/prompts/animation_acc.yaml` |
| `infer_audio2vid_pose_acc.py` | Accelerated audio + pose-driven animation | `configs/prompts/animation_pose_acc.yaml` |
| `demo_motion_sync.py` | Motion alignment between reference image and video | N/A |

### Usage Examples

Basic audio-driven animation:
```bash
python -u infer_audio2vid.py
```

Audio + pose-driven animation:
```bash
python -u infer_audio2vid_pose.py
```

To run with your own images and audio, edit the corresponding config file. For example, for `infer_audio2vid.py`:

1. Edit `configs/prompts/animation.yaml`
2. Add your test case by adding:
   ```yaml
   test_cases:
     "path/to/your/image":
       - "path/to/your/audio"
   ```
3. Run the script as above

### Configuration Options

Each script uses a YAML configuration file that contains:
- Model paths
- Inference parameters
- Test cases (image and audio path pairs)

```mermaid
flowchart LR
    subgraph "Command Line Scripts"
        infer_audio2vid["infer_audio2vid.py"]
        infer_audio2vid_pose["infer_audio2vid_pose.py"]
        infer_audio2vid_acc["infer_audio2vid_acc.py"]
        infer_audio2vid_pose_acc["infer_audio2vid_pose_acc.py"]
        demo_motion_sync["demo_motion_sync.py"]
    end
    
    subgraph "Config Files"
        animation["animation.yaml"]
        animation_pose["animation_pose.yaml"]
        animation_acc["animation_acc.yaml"]
        animation_pose_acc["animation_pose_acc.yaml"]
    end
    
    infer_audio2vid --> animation
    infer_audio2vid_pose --> animation_pose
    infer_audio2vid_acc --> animation_acc
    infer_audio2vid_pose_acc --> animation_pose_acc
    
    subgraph "Pipeline Instances"
        Audio2Video["Audio2VideoPipeline.__call__()"]
        AudioPose2Video["AudioPose2VideoPipeline.__call__()"]
    end
    
    infer_audio2vid & infer_audio2vid_acc --> Audio2Video
    infer_audio2vid_pose & infer_audio2vid_pose_acc --> AudioPose2Video
    
    Audio2Video & AudioPose2Video --> Output["Generated Video Files"]
```

Sources: [README.md:203-243]()

## Web GUI (Gradio Interface)

The Web GUI provides a graphical interface using Gradio, making it easier for users without programming experience to use EchoMimic.

### Running the Web GUI

```bash
python -u webgui.py --server_port=3000
```

The Web GUI will then be accessible through a web browser at http://localhost:3000 (or whichever port you specify).

### Interface Components

The Web GUI interface includes:

1. **Input Section**:
   - Reference Image uploader
   - Audio file uploader

2. **Output Section**:
   - Generated video display

3. **Configuration Section** (collapsible):
   - Width and Height sliders
   - Length slider (maximum frames)
   - Seed control
   - Face mask and crop dilation ratio controls
   - Context frames and overlap settings
   - CFG (Classifier-Free Guidance) slider
   - Steps slider (diffusion steps)
   - Sample rate and FPS controls
   - Device selection (CUDA/CPU)

4. **Generate Button**:
   - Processes inputs and generates the animated video

```mermaid
classDiagram
    class WebGUI {
        +process_video()
        +generate_video()
    }
    
    class InputSection {
        +uploaded_img
        +uploaded_audio
    }
    
    class ConfigSection {
        +width
        +height
        +length
        +seed
        +facemask_dilation_ratio
        +facecrop_dilation_ratio
        +context_frames
        +context_overlap
        +cfg
        +steps
        +sample_rate
        +fps
        +device
    }
    
    class OutputSection {
        +output_video
    }
    
    class Pipeline {
        +Audio2VideoPipeline.__call__()
    }
    
    WebGUI --> InputSection
    WebGUI --> ConfigSection
    WebGUI --> OutputSection
    WebGUI --> Pipeline
    Pipeline --> OutputSection
```

### Web GUI Workflow

1. User uploads a reference image and audio file
2. User adjusts configuration parameters (or keeps defaults)
3. User clicks "Generate Video" button
4. System detects and crops the face in the reference image
5. System processes the audio and applies it to animate the reference image
6. Generated video is displayed and can be downloaded

Sources: [webgui.py:1-270]()

## ComfyUI Integration

ComfyUI is a node-based UI for Stable Diffusion and other generative AI models. EchoMimic provides integration with ComfyUI through a separate extension repository.

### Features

- Node-based workflow for EchoMimic animations
- Integration with other ComfyUI nodes for pre/post-processing
- Visual workflow creation rather than script editing

### Availability

The ComfyUI integration is available as a third-party extension at: https://github.com/smthemex/ComfyUI_EchoMimic

```mermaid
flowchart TD
    subgraph "ComfyUI Interface"
        RefImageNode["Reference Image Node"]
        AudioNode["Audio Input Node"]
        EchoMimicNode["EchoMimic Processing Node"]
        ConfigNode["Configuration Node"]
        OutputNode["Video Output Node"]
    end
    
    RefImageNode --> EchoMimicNode
    AudioNode --> EchoMimicNode
    ConfigNode --> EchoMimicNode
    EchoMimicNode --> OutputNode
    
    subgraph "EchoMimic Core"
        Audio2VideoPipeline["Audio2VideoPipeline"]
        AudioPose2VideoPipeline["AudioPose2VideoPipeline"]
    end
    
    EchoMimicNode --> Audio2VideoPipeline
    EchoMimicNode --> AudioPose2VideoPipeline
```

Sources: [README.md:39]()

## Relationship Between User Interfaces and Core Components

All user interfaces ultimately connect to the same underlying pipeline components, differing only in how they accept input and present output.

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        WebGUI["Web GUI (Gradio)"]
        ComfyUI["ComfyUI Integration"]
    end
    
    subgraph "Entry Points"
        infer_scripts["Inference Scripts\n(infer_audio2vid.py, etc.)"]
        webgui_py["webgui.py"]
        comfyui_adapter["ComfyUI Adapter"]
    end
    
    subgraph "Core Components"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        AudioProc["Audio Processor"]
        FaceLocator["Face Locator"]
    end
    
    subgraph "Pipelines"
        A2V["Audio2VideoPipeline"]
        AP2V["AudioPose2VideoPipeline"]
    end
    
    CLI --> infer_scripts
    WebGUI --> webgui_py
    ComfyUI --> comfyui_adapter
    
    infer_scripts --> A2V
    infer_scripts --> AP2V
    webgui_py --> A2V
    comfyui_adapter --> A2V
    comfyui_adapter --> AP2V
    
    A2V & AP2V --> VAE
    A2V & AP2V --> RefUNet
    A2V & AP2V --> DenoiseUNet
    A2V & AP2V --> AudioProc
    A2V & AP2V --> FaceLocator
```

### Data Flow Through User Interfaces

Regardless of which interface is used, the data flow follows a similar pattern:

1. Reference image and audio inputs are provided
2. Configuration parameters are specified
3. Face detection and cropping are performed
4. Audio features are extracted
5. The animation pipeline is executed
6. The generated video is rendered

The primary differences between interfaces are:
- CLI: Configured through YAML files and command-line arguments
- Web GUI: Configured through interactive UI elements
- ComfyUI: Configured through node connections and properties

Sources: [README.md:203-252](), [webgui.py:1-270]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_acc.py](infer_audio2vid_acc.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)
- [infer_audio2vid_pose_acc.py](infer_audio2vid_pose_acc.py)

</details>



This page documents the command line scripts available in EchoMimic for generating talking head videos from audio inputs. These scripts provide direct access to EchoMimic's audio-driven portrait animation capabilities without requiring a graphical user interface. For information about the web-based interface, see [Web GUI](#4.2).

## Overview

EchoMimic offers four main command line scripts for different generation scenarios:

```mermaid
flowchart LR
    subgraph "Command Line Scripts"
        A["infer_audio2vid.py"]
        B["infer_audio2vid_pose.py"]
        C["infer_audio2vid_acc.py"]
        D["infer_audio2vid_pose_acc.py"]
    end
    
    A --> P1["Audio2VideoPipeline"]
    B --> P2["AudioPose2VideoPipeline"]
    C --> P3["Audio2VideoPipeline\nAccelerated"]
    D --> P4["AudioPose2VideoPipeline\nAccelerated"]
    
    P1 & P2 & P3 & P4 --> OUT["Generated Video"]
```

Sources: [infer_audio2vid.py:1-257](), [infer_audio2vid_pose.py:1-252](), [infer_audio2vid_acc.py:1-257](), [infer_audio2vid_pose_acc.py:1-334]()

## Script Types and Use Cases

Each script serves a specific purpose:

| Script | Purpose | Ideal Use Case |
|--------|---------|----------------|
| `infer_audio2vid.py` | Standard audio-to-video conversion | When you need high-quality face animation with audio |
| `infer_audio2vid_pose.py` | Pose-controlled audio-to-video | When you need to control facial expressions with pose data |
| `infer_audio2vid_acc.py` | Accelerated audio-to-video | When speed is more important than maximum quality |
| `infer_audio2vid_pose_acc.py` | Accelerated pose-controlled generation | When you need both pose control and faster generation |

Sources: [infer_audio2vid.py:1-10](), [infer_audio2vid_pose.py:1-10](), [infer_audio2vid_acc.py:1-10](), [infer_audio2vid_pose_acc.py:1-10]()

## Common Workflow

```mermaid
flowchart TD
    Start["Run Script"] --> Args["Parse Arguments"]
    Args --> Config["Load Configuration"]
    Config --> Model["Initialize Models"]
    Model --> Pipe["Set Up Pipeline"]
    Pipe --> Process["Process Files from Config"]
    Process --> Generate["Generate Video"]
    Generate --> Save["Save Output"]
    
    subgraph "Pipeline Components"
        VAE["VAE"]
        RefUNet["ReferenceUNet"]
        DenoiseUNet["DenoisingUNet"]
        Audio["AudioGuider"]
        Face["FaceLocator"]
        Sched["Scheduler"]
    end
    
    Pipe --> VAE & RefUNet & DenoiseUNet & Audio & Face & Sched
```

Sources: [infer_audio2vid.py:91-176](), [infer_audio2vid_pose.py:72-159](), [infer_audio2vid_acc.py:91-176](), [infer_audio2vid_pose_acc.py:78-166]()

## Common Command Line Arguments

Below is a table of the most commonly used arguments across all inference scripts:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--config` | string | varies by script | Path to the configuration YAML file |
| `-W` | int | 512 | Width of the output video |
| `-H` | int | 512 | Height of the output video |
| `-L` | int | 1200/240 | Maximum length of the output video in frames |
| `--seed` | int | 420 | Random seed for reproducibility |
| `--facemusk_dilation_ratio` | float | 0.1 | Dilation ratio for face mask |
| `--facecrop_dilation_ratio` | float | 0.5 | Dilation ratio for face cropping |
| `--context_frames` | int | 12 | Number of context frames to process at once |
| `--context_overlap` | int | 3 | Number of overlapping frames between contexts |
| `--cfg` | float | 2.5/1.0 | Classifier-free guidance scale (lower in accelerated) |
| `--steps` | int | 30/6 | Number of diffusion steps (lower in accelerated) |
| `--sample_rate` | int | 16000 | Audio sample rate |
| `--fps` | int | 24 | Frames per second for the output video |
| `--device` | string | "cuda" | Device to use for computation |

Sources: [infer_audio2vid.py:51-72](), [infer_audio2vid_pose.py:34-56](), [infer_audio2vid_acc.py:51-72](), [infer_audio2vid_pose_acc.py:38-62]()

## Script-Specific Arguments

### Pose-Controlled Scripts Only

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--crop_face` | int | 1 | Whether to crop faces (0=no, 1=yes) |

Sources: [infer_audio2vid_pose.py:41](), [infer_audio2vid_pose_acc.py:50]()

### Accelerated Pose Script Only

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--motion_sync` | int | 1 | Whether to synchronize motion (0=no, 1=yes) |
| `--paste_back` | int | 0 | Whether to paste the generated face back onto the original image (0=no, 1=yes) |

Sources: [infer_audio2vid_pose_acc.py:51-52]()

## Basic Usage Examples

### Standard Audio-to-Video Generation

```bash
python infer_audio2vid.py --config ./configs/prompts/animation.yaml \
                         -W 512 -H 512 \
                         --steps 30 --cfg 2.5 \
                         --seed 420
```

Sources: [infer_audio2vid.py:256-257]()

### Pose-Controlled Audio-to-Video Generation

```bash
python infer_audio2vid_pose.py --config ./configs/prompts/animation_pose.yaml \
                              -W 512 -H 512 \
                              --steps 30 --cfg 2.5 \
                              --seed 420
```

Sources: [infer_audio2vid_pose.py:251-252]()

### Accelerated Audio-to-Video Generation

```bash
python infer_audio2vid_acc.py --config ./configs/prompts/animation_acc.yaml \
                             -W 512 -H 512 \
                             --steps 6 --cfg 1.0 \
                             --seed 420
```

Sources: [infer_audio2vid_acc.py:256-257]()

### Accelerated Pose-Controlled Audio-to-Video Generation

```bash
python infer_audio2vid_pose_acc.py --config ./configs/prompts/animation_pose_acc.yaml \
                                  -W 512 -H 512 \
                                  --steps 6 --cfg 1.0 \
                                  --motion_sync 1 --paste_back 0 \
                                  --seed 420
```

Sources: [infer_audio2vid_pose_acc.py:332-333]()

## Configuration Files

Each script uses a corresponding YAML configuration file to specify input files and model parameters:

```mermaid
graph TD
    subgraph "Script and Config Files"
        S1["infer_audio2vid.py"] --> C1["animation.yaml"]
        S2["infer_audio2vid_pose.py"] --> C2["animation_pose.yaml"]
        S3["infer_audio2vid_acc.py"] --> C3["animation_acc.yaml"]
        S4["infer_audio2vid_pose_acc.py"] --> C4["animation_pose_acc.yaml"]
    end
    
    subgraph "Config Structure"
        C["Configuration"] --- M["Model Paths"]
        C --- T["Test Cases"]
        C --- P["Pipeline Parameters"]
        
        M --- M1["reference_unet_path"]
        M --- M2["denoising_unet_path"]
        M --- M3["face_locator_path"]
        M --- M4["audio_model_path"]
        M --- M5["motion_module_path"]
        
        T --- T1["Reference Images"]
        T1 --- T2["Audio Files/Pose Data"]
        
        P --- P1["weight_dtype"]
        P --- P2["inference_config"]
    end
```

Sources: [infer_audio2vid.py:94-97](), [infer_audio2vid_pose.py:75-78](), [infer_audio2vid_acc.py:94-97](), [infer_audio2vid_pose_acc.py:81-84]()

## Pipeline Execution Flow

The following diagram shows the execution flow when running any of the inference scripts:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "Inference Script"
    participant Config as "Config File"
    participant Models as "Model Initialization"
    participant Pipeline as "Pipeline"
    participant Output as "Output"
    
    User->>Script: Run with arguments
    Script->>Config: Load configuration
    Script->>Models: Initialize VAE
    Script->>Models: Initialize Reference UNet
    Script->>Models: Initialize Denoising UNet
    Script->>Models: Initialize Face Locator
    Script->>Models: Initialize Audio Processor
    Script->>Models: Initialize Face Detector
    
    Models->>Pipeline: Create pipeline
    Script->>Config: Get test cases
    
    loop For each reference image and audio file
        Script->>Script: Prepare face mask
        Script->>Pipeline: Call pipeline
        Pipeline->>Output: Generate video
        Script->>Output: Save video
        Script->>Output: Add audio to video
    end
```

Sources: [infer_audio2vid.py:91-253](), [infer_audio2vid_pose.py:72-248](), [infer_audio2vid_acc.py:91-253](), [infer_audio2vid_pose_acc.py:78-288]()

## Face Processing

All scripts perform face detection and processing before generating videos:

```mermaid
flowchart TD
    Input["Input Reference Image"] --> Detect["Face Detection (MTCNN)"]
    Detect --> HasFace{"Face Detected?"}
    HasFace -- Yes --> Crop["Crop Face with Dilation"]
    HasFace -- No --> FullMask["Use Full Image Mask"]
    Crop --> Resize["Resize to Target Dimensions"]
    FullMask --> Pipeline["Pipeline Input"]
    Resize --> Pipeline
```

Sources: [infer_audio2vid.py:196-223](), [infer_audio2vid_pose.py:185-203](), [infer_audio2vid_acc.py:196-223](), [infer_audio2vid_pose_acc.py:190-211]()

## Output Generation

The output process includes:

1. Generating the animated video
2. Saving the video file
3. Adding the original audio to the video
4. (Optional in pose_acc) Pasting the generated face back onto the original image

```mermaid
flowchart LR
    Generate["Generate Video"] --> Save["Save Raw Video"]
    Save --> AddAudio["Add Original Audio"]
    AddAudio --> Final["Final Video with Audio"]
    
    subgraph "Optional for pose_acc"
        AddAudio --> PasteBack["Paste Face Back"]
        PasteBack --> SaveAgain["Save Composited Video"]
    end
```

Sources: [infer_audio2vid.py:241-253](), [infer_audio2vid_pose.py:236-248](), [infer_audio2vid_acc.py:241-253](), [infer_audio2vid_pose_acc.py:272-328]()

## Advanced Features

### Motion Synchronization (pose_acc only)

For the accelerated pose-controlled script, motion synchronization is available:

```mermaid
flowchart TD
    Start["Check motion_sync flag"] --> IsEnabled{"Enabled?"}
    IsEnabled -- No --> Skip["Skip Motion Sync"]
    IsEnabled -- Yes --> IsVideo{"Is Pose Dir a Video?"}
    IsVideo -- No --> Skip
    IsVideo -- Yes --> Extract["Extract Landmarks"]
    Extract --> Sync["Sync Motion"]
    Sync --> Save["Save Synced Pose Data"]
```

Sources: [infer_audio2vid_pose_acc.py:213-240]()

### Face Paste-back (pose_acc only)

For the accelerated pose-controlled script, face paste-back is available to composite the generated face onto the original image:

```mermaid
flowchart TD
    Start["Check paste_back flag"] --> IsEnabled{"Enabled?"}
    IsEnabled -- No --> Skip["Skip Paste-back"]
    IsEnabled -- Yes --> Resize["Resize Face to Original Size"]
    Resize --> CreateMask["Create Alpha Mask"]
    CreateMask --> Composite["Composite Face and Original"]
    Composite --> Save["Save Composited Video"]
```

Sources: [infer_audio2vid_pose_acc.py:290-328]()

## Troubleshooting

Common issues when using the command line interface include:

1. FFmpeg not found - The scripts will try to locate FFmpeg or use the path in the FFMPEG_PATH environment variable
2. CUDA device not available - Will fall back to CPU if CUDA is specified but not available
3. Face detection failure - Will use the entire image if no face is detected

Sources: [infer_audio2vid.py:34-49](), [infer_audio2vid.py:101-102](), [infer_audio2vid.py:200-203]()

---

# Page: Web GUI

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [webgui.py](webgui.py)

</details>



This document provides detailed information about the web-based graphical user interface (Web GUI) for EchoMimic. The Web GUI offers an accessible way to interact with the EchoMimic audio-driven portrait animation system without requiring command-line knowledge. For information about using EchoMimic through command-line scripts, see [Command Line Interface](#4.1).

## Overview

The Web GUI provides a browser-based interface for generating talking head videos using the EchoMimic system. It allows users to upload a reference image and audio file, configure generation parameters, and generate an animated video with synchronized audio.

```mermaid
flowchart LR
    subgraph "Web GUI Components"
        WebGUI["webgui.py\nGradio Interface"]
        RefImage["Reference Image\nUpload"]
        AudioUpload["Audio File\nUpload"] 
        ConfigPanel["Configuration\nOptions"]
        GenButton["Generation\nButton"]
        VideoOutput["Video\nOutput"]
    end
    
    subgraph "EchoMimic Core"
        A2VPipe["Audio2VideoPipeline"]
        Models["Model Components\nVAE/UNets/etc"]
    end
    
    User --> WebGUI
    RefImage & AudioUpload & ConfigPanel --> WebGUI
    WebGUI --> GenButton
    GenButton --> A2VPipe
    A2VPipe --> Models
    A2VPipe --> VideoOutput
    VideoOutput --> User
```

Sources: [webgui.py:204-214](), [README.md:246-252]()

## Starting the Web GUI

The Web GUI is implemented using the Gradio framework and can be launched with the following command:

```
python -u webgui.py --server_port=3000
```

The Web GUI accepts several command-line arguments:

- `--server_name`: The server hostname (default: '0.0.0.0')
- `--server_port`: The port to run the server on (default: 7680)

Once started, you can access the interface by navigating to the server address in a web browser.

Sources: [webgui.py:260-269](), [README.md:246-252]()

## Interface Layout and Components

The Web GUI consists of several key sections organized into a user-friendly layout:

```mermaid
flowchart TD
    subgraph "EchoMimic Web GUI"
        Title["Title Banner"]
        
        subgraph "Input Section"
            RefImg["Reference Image\nUpload"]
            AudioInput["Audio File\nUpload"]
        end
        
        subgraph "Output Section"
            VideoOut["Generated Video\nDisplay"]
        end
        
        subgraph "Configuration Accordion"
            Params["Generation Parameters\n- Width/Height\n- Length\n- Seed\n- Face Parameters\n- Context Frames\n- CFG/Steps\n- FPS/Sample Rate"]
        end
        
        GenBtn["Generate Video Button"]
    end
    
    Title --> RefImg & AudioInput
    RefImg & AudioInput & Params --> GenBtn
    GenBtn --> VideoOut
```

Sources: [webgui.py:204-228]()

### Input Components
- **Reference Image**: Upload panel for the source portrait image
- **Input Audio**: Upload panel for the audio file that will drive the animation

### Configuration Options
The configuration accordion contains numerous parameters that control the generation process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| Width | 512 | Output video width in pixels |
| Height | 512 | Output video height in pixels |
| Length | 1200 | Maximum number of frames to generate |
| Seed | 420 | Random seed for reproducible results |
| Facemask Dilation Ratio | 0.1 | Controls face mask expansion |
| Facecrop Dilation Ratio | 0.5 | Controls face crop area expansion |
| Context Frames | 12 | Number of frames processed together |
| Context Overlap | 3 | Number of overlapping frames between contexts |
| CFG | 2.5 | Classifier-free guidance scale |
| Steps | 30 | Number of denoising steps |
| Sample Rate | 16000 | Audio sample rate |
| FPS | 24 | Output video frames per second |
| Device | "cuda" | Processing device (CUDA GPU or CPU) |

Sources: [webgui.py:30-44](), [webgui.py:214-227]()

## Generation Process

When a user clicks the "Generate Video" button, the following process occurs:

```mermaid
sequenceDiagram
    participant User
    participant WebGUI as "Web GUI"
    participant FaceDetector as "Face Detector (MTCNN)"
    participant Pipeline as "Audio2VideoPipeline"
    participant Models as "EchoMimic Models"
    participant FileSystem as "File System"

    User->>WebGUI: Upload Reference Image
    User->>WebGUI: Upload Audio File
    User->>WebGUI: Configure Parameters
    User->>WebGUI: Click Generate Button
    WebGUI->>FaceDetector: Detect Face in Image
    FaceDetector->>WebGUI: Return Face Bounding Box
    WebGUI->>WebGUI: Create Face Mask
    WebGUI->>WebGUI: Crop and Resize Face
    WebGUI->>Pipeline: Call with Image, Audio, and Parameters
    Pipeline->>Models: Process with VAE, UNets, etc.
    Models->>Pipeline: Return Generated Video Frames
    Pipeline->>WebGUI: Return Video without Audio
    WebGUI->>FileSystem: Save Temporary Video
    WebGUI->>FileSystem: Combine Video with Audio
    FileSystem->>WebGUI: Return Final Video
    WebGUI->>User: Display Final Video
```

Sources: [webgui.py:141-202](), [webgui.py:231-238]()

## Technical Implementation

The Web GUI is built on the following key components:

### Model Initialization

Before displaying the interface, the script initializes all required EchoMimic models:

1. **VAE**: Loads the pretrained Variational Autoencoder
2. **Reference UNet**: Processes the reference image
3. **Denoising UNet**: Generates the animated frames with motion
4. **Face Locator**: Identifies and processes facial regions
5. **Audio Processor**: Extracts features from audio input
6. **Face Detector**: MTCNN model for facial detection

These initialized models are then assembled into an `Audio2VideoPipeline` that handles the entire generation process.

```mermaid
flowchart TD
    subgraph "Model Initialization Flow"
        Config["Configuration Loading\nconfig.yaml"]
        VAE["VAE Initialization\nsd-vae-ft-mse"]
        RefUNet["Reference UNet\nInitialization"]
        DenoiseUNet["Denoising UNet\nInitialization"]
        FaceLocator["Face Locator\nInitialization"]
        AudioProc["Audio Processor\nInitialization\nwhisper_tiny.pt"]
        FaceDetect["Face Detector\nInitialization\nMTCNN"]
        Pipeline["Audio2VideoPipeline\nAssembly"]
        GradioUI["Gradio UI\nSetup"]
    end
    
    Config --> VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProc & FaceDetect
    VAE & RefUNet & DenoiseUNet & FaceLocator & AudioProc --> Pipeline
    FaceDetect -.-> FaceProcessing
    Pipeline --> GradioUI
    
    subgraph "Face Processing"
        FaceDetection["detect()"]
        SelectFace["select_face()"]
        Masking["Face Masking"]
        Cropping["Face Cropping"]
    end
```

Sources: [webgui.py:53-125](), [webgui.py:127-139]()

### Video Processing Workflow

The actual video generation process involves several key steps:

1. **Face Detection and Processing**:
   - Detect faces in the reference image using MTCNN
   - Select the most prominent face based on size and detection confidence
   - Create a face mask for controlling animation regions
   - Crop and pad the face based on configurable dilation ratios

2. **Pipeline Processing**:
   - Convert the processed image and mask to the required format
   - Invoke the Audio2VideoPipeline with all parameters
   - Generate the video frames through the diffusion process

3. **Post-Processing**:
   - Save the generated video frames to a temporary file
   - Add the original audio track to the video
   - Return the final video to the UI for display

Sources: [webgui.py:141-202]()

## Usage Tips

1. **Face Detection**: For best results, use reference images with a clear, well-lit face. The system automatically detects the largest face in the image.

2. **GPU Requirements**: The Web GUI is designed to run on CUDA-enabled GPUs for reasonable performance. CPU mode is technically supported but will be extremely slow.

3. **Memory Considerations**: Higher resolution videos and larger context frame settings require more GPU memory. If you encounter out-of-memory errors, try reducing width, height, or context frames.

4. **Generation Time**: Video generation can take several minutes depending on the length of the audio and your hardware specifications.

5. **Configuration Adjustments**:
   - Increasing the facemask/facecrop dilation ratios can help with faces near the edge of the image
   - The default CFG value of 2.5 produces good results for most cases
   - Higher step counts improve quality but increase generation time

Sources: [webgui.py:30-44](), [README.md:150-152]()

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/prompts/animation_acc.yaml](configs/prompts/animation_acc.yaml)
- [configs/prompts/animation_pose_acc.yaml](configs/prompts/animation_pose_acc.yaml)
- [src/utils/step_func.py](src/utils/step_func.py)

</details>



This page documents the configuration system in EchoMimic, which controls how the various audio-driven portrait animation pipelines function. EchoMimic uses YAML configuration files to specify model paths, inference parameters, and test cases. For information about the different pipelines available in EchoMimic, see [Pipelines](#3).

## Configuration Files Overview

EchoMimic uses a hierarchical configuration system with YAML files organized in the `configs/` directory. The configuration files control all aspects of the system, from model loading to inference parameters and test case definitions.

```mermaid
flowchart TD
    subgraph "Configuration System"
        direction TB
        ConfigFiles["Configuration Files"] --> PromptConfigs["Prompt Configs"]
        ConfigFiles --> InferenceConfigs["Inference Configs"]
        
        subgraph "Prompt Configs"
            direction TB
            Animation["animation.yaml"]
            AnimationPose["animation_pose.yaml"]
            AnimationAcc["animation_acc.yaml"]
            AnimationPoseAcc["animation_pose_acc.yaml"]
        end
        
        subgraph "Inference Configs"
            InferenceV2["inference_v2.yaml"]
        end
    end
    
    PromptConfigs --> |loads| Models["Model Paths"]
    PromptConfigs --> |defines| TestCases["Test Cases"]
    PromptConfigs --> |references| InferenceConfigs
    
    Models --> |used by| Pipeline["Pipeline Initialization"]
    TestCases --> |used by| Inference["Inference Process"]
    InferenceConfigs --> |configures| InferenceParams["Inference Parameters"]
```

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

## Configuration File Types

EchoMimic provides different configuration files for different pipeline variants:

| Configuration File | Purpose |
|-------------------|---------|
| `animation.yaml` | Standard audio-to-video pipeline |
| `animation_pose.yaml` | Audio-to-video with pose control |
| `animation_acc.yaml` | Accelerated audio-to-video pipeline |
| `animation_pose_acc.yaml` | Accelerated audio-to-video with pose control |

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml](), [README.md:205-242]()

## Configuration Structure

Each configuration file follows a consistent structure with several key sections. The following diagram illustrates the structure of a typical configuration file:

```mermaid
classDiagram
    class ConfigFile {
        dependency_models
        echo_mimic_checkpoint
        denoising_model_configs
        test_cases
    }
    
    class DependencyModels {
        pretrained_base_model_path
        pretrained_vae_path
        audio_model_path
    }
    
    class EchoMimicCheckpoint {
        denoising_unet_path
        reference_unet_path
        face_locator_path
        motion_module_path
    }
    
    class DenoisingModelConfigs {
        inference_config
        weight_dtype
    }
    
    class TestCases {
        image_path[]: audio_path[]
    }
    
    ConfigFile *-- DependencyModels
    ConfigFile *-- EchoMimicCheckpoint
    ConfigFile *-- DenoisingModelConfigs
    ConfigFile *-- TestCases
```

Sources: [configs/prompts/animation_acc.yaml:1-14](), [configs/prompts/animation_pose_acc.yaml:1-14]()

## Configuration Parameters

### Dependency Models

This section defines paths to external pretrained models that EchoMimic depends on:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `pretrained_base_model_path` | Path to the base diffusion model | `"./pretrained_weights/sd-image-variations-diffusers"` |
| `pretrained_vae_path` | Path to the VAE model | `"./pretrained_weights/sd-vae-ft-mse"` |
| `audio_model_path` | Path to the Whisper audio model | `"./pretrained_weights/audio_processor/whisper_tiny.pt"` |

Sources: [configs/prompts/animation_pose_acc.yaml:1-4](), [configs/prompts/animation_acc.yaml:1-4]()

### EchoMimic Checkpoints

This section defines paths to the core EchoMimic model components:

| Parameter | Description | Default Value (Standard) | Default Value (Accelerated) |
|-----------|-------------|-------------------------|----------------------------|
| `denoising_unet_path` | Path to the denoising UNet | `"./pretrained_weights/denoising_unet.pth"` | `"./pretrained_weights/denoising_unet_acc.pth"` |
| `reference_unet_path` | Path to the reference UNet | `"./pretrained_weights/reference_unet.pth"` | Same |
| `face_locator_path` | Path to the face locator model | `"./pretrained_weights/face_locator.pth"` | Same |
| `motion_module_path` | Path to the motion module | `"./pretrained_weights/motion_module.pth"` | `"./pretrained_weights/motion_module_acc.pth"` |

Different pipeline variants use different model variants, particularly for accelerated inference.

Sources: [configs/prompts/animation_pose_acc.yaml:6-10](), [configs/prompts/animation_acc.yaml:6-10]()

### Denoising Model Configs

This section defines inference parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `inference_config` | Path to the inference configuration file | `"./configs/inference/inference_v2.yaml"` |
| `weight_dtype` | Data type for model weights during inference | `"fp16"` |

Sources: [configs/prompts/animation_pose_acc.yaml:12-14](), [configs/prompts/animation_acc.yaml:12-14]()

### Test Cases

This section defines the input images and audio files for testing:

```yaml
test_cases:
  "./assets/test_imgs/a.png":
    - "./assets/test_audios/echomimic_en.wav"
  "./assets/test_imgs/b.png":
    - "./assets/test_audios/echomimic_en_girl.wav"
```

For pose-controlled animation, pose data is also specified:

```yaml
test_cases:
  "./assets/test_pose_demo/d.jpg":
    - "./assets/test_pose_demo_audios/movie_0_clip_0.wav"
    - "./assets/test_pose_demo_pose"
```

Sources: [configs/prompts/animation_pose_acc.yaml:16-21](), [configs/prompts/animation_acc.yaml:16-27]()

## Configuration Flow in the System

The following diagram illustrates how configuration files are used in the EchoMimic system:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Inference Script"
    participant Config as "Configuration File"
    participant Pipeline as "Pipeline"
    participant Components as "Model Components"
    
    User->>Script: Run inference script
    Script->>Config: Load configuration
    Config-->>Script: Configuration parameters
    
    Script->>Components: Load models using paths
    Components-->>Script: Loaded models
    
    Script->>Pipeline: Initialize with models
    Pipeline-->>Script: Pipeline instance
    
    Script->>Config: Get test cases
    Config-->>Script: Test cases
    
    loop For each test case
        Script->>Pipeline: Run inference
        Pipeline-->>Script: Generated video
        Script->>User: Save output video
    end
```

Sources: [README.md:202-242]()

## Configuration Usage for Different Pipelines

### Standard Audio-to-Video Pipeline

To use the standard audio-to-video pipeline, modify `animation.yaml` and run:

```bash
python -u infer_audio2vid.py
```

### Audio-Pose-Driven Pipeline 

To use the audio-pose-driven pipeline, modify `animation_pose.yaml` and run:

```bash
python -u infer_audio2vid_pose.py
```

### Accelerated Pipelines

For faster inference (approximately 10x speedup), use the accelerated configurations:

```bash
python -u infer_audio2vid_acc.py     # For audio-only
python -u infer_audio2vid_pose_acc.py # For audio+pose
```

Sources: [README.md:219-242]()

## Configuration Relationship with System Components

The following diagram shows how configuration parameters map to system components:

```mermaid
graph TD
    subgraph "Configuration Parameters"
        BaseModelPath["pretrained_base_model_path"]
        VAEPath["pretrained_vae_path"]
        AudioModelPath["audio_model_path"]
        DenoisingUNetPath["denoising_unet_path"]
        ReferenceUNetPath["reference_unet_path"]
        FaceLocatorPath["face_locator_path"]
        MotionModulePath["motion_module_path"]
        WeightDType["weight_dtype"]
    end
    
    subgraph "System Components"
        VAE["VAE"]
        RefUNet["ReferenceUNet"]
        DenoiseUNet["DenoisingUNet"]
        FaceLocator["FaceLocator"]
        AudioProc["AudioProcessor"]
        MotionModule["MotionModule"]
        Pipeline["Pipeline Class"]
    end
    
    BaseModelPath --> RefUNet
    BaseModelPath --> DenoiseUNet
    VAEPath --> VAE
    AudioModelPath --> AudioProc
    DenoisingUNetPath --> DenoiseUNet
    ReferenceUNetPath --> RefUNet
    FaceLocatorPath --> FaceLocator
    MotionModulePath --> MotionModule
    WeightDType --> |Affects all models| VAE
    WeightDType --> |Affects all models| RefUNet
    WeightDType --> |Affects all models| DenoiseUNet
    WeightDType --> |Affects all models| FaceLocator
    WeightDType --> |Affects all models| MotionModule
    
    VAE --> Pipeline
    RefUNet --> Pipeline
    DenoiseUNet --> Pipeline
    FaceLocator --> Pipeline
    AudioProc --> Pipeline
    MotionModule --> Pipeline
```

Sources: [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

## Advanced Configuration

### Memory Optimization

The `weight_dtype` parameter controls memory usage:
- `fp16`: Uses half-precision floating point (reduces memory usage)
- `fp32`: Uses full-precision floating point (higher accuracy but more memory)

### Inference Parameters

The inference configuration file (`inference_v2.yaml`) contains additional parameters:

- Sampling steps
- Guidance scale
- Context frames and overlap
- DDIM scheduler parameters

### Step Function Configuration

EchoMimic uses special stepping functions for the diffusion process, defined in [src/utils/step_func.py:1-37](). These functions control how the denoising process works during inference.

Sources: [src/utils/step_func.py:1-37]()

## Creating Custom Configurations

To create a custom configuration for your own use case:

1. Copy one of the existing configuration files
2. Modify the model paths if you're using custom models
3. Update the test cases section with your input images and audio files
4. For pose-controlled animation, ensure you have the appropriate pose data

Example of a custom test case configuration:

```yaml
test_cases:
  "./path/to/your/reference_image.jpg":
    - "./path/to/your/audio_file.wav"
```

Sources: [README.md:212-216]()

## Configuration Best Practices

1. **Keep Default Model Paths**: Unless you have custom models, keep the default paths to pretrained models
2. **Use Accelerated Models**: For faster inference, use the accelerated pipeline configurations
3. **Memory Management**: If you encounter out-of-memory errors, ensure you're using `fp16` for `weight_dtype`
4. **Test Case Organization**: Organize your test cases logically, with one reference image per audio file
5. **File Path Consistency**: Ensure all file paths are correctly specified relative to the project root

Sources: [README.md:205-242](), [configs/prompts/animation_acc.yaml](), [configs/prompts/animation_pose_acc.yaml]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/prompts/animation_pose_acc.yaml](configs/prompts/animation_pose_acc.yaml)
- [src/utils/step_func.py](src/utils/step_func.py)
- [src/utils/util.py](src/utils/util.py)

</details>



## Overview

This document details the utility functions used throughout the EchoMimic system. These utilities support various operations from random seed management to video processing and diffusion model calculations. The utilities are primarily located in the `src/utils` directory and provide core functionality used by the main pipelines and components described in [System Architecture](#2) and [Pipelines](#3).

```mermaid
graph TD
    subgraph "EchoMimic Utilities"
        A["General Utilities"]
        B["Video Processing"]
        C["Image Processing"]
        D["Model Management"]
        E["Diffusion Step Functions"]
    end

    A --> A1["seed_everything()"]
    A --> A2["import_filename()"]
    
    B --> B1["save_videos_from_pil()"]
    B --> B2["save_videos_grid()"]
    B --> B3["read_frames()"]
    B --> B4["get_fps()"]
    
    C --> C1["crop_and_pad()"]
    
    D --> D1["delete_additional_ckpt()"]
    
    E --> E1["get_alpha()"]
    E --> E2["psuedo_velocity_wrt_noisy_and_timestep()"]
    E --> E3["origin_by_velocity_and_sample()"]
```

Sources: [src/utils/util.py:1-165](), [src/utils/step_func.py:1-37]()

## General Utilities

### Random Seed Management

The `seed_everything()` function ensures reproducibility across runs by setting fixed random seeds for Python's `random` module, NumPy, PyTorch CPU, and PyTorch CUDA operations.

```python
def seed_everything(seed):
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)
    np.random.seed(seed % (2**32))
    random.seed(seed)
```

### Dynamic Module Import

The `import_filename()` function allows dynamic loading of Python modules from file paths, which is useful for loading configuration or custom components at runtime.

```python
def import_filename(filename):
    spec = importlib.util.spec_from_file_location("mymodule", filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module
```

Sources: [src/utils/util.py:16-32]()

## Video Processing Utilities

The video processing utilities handle the creation, manipulation, and analysis of video files within the EchoMimic system.

### Video Saving Functions

```mermaid
flowchart TD
    A["PIL Images"] --> B["save_videos_from_pil()"]
    C["Tensor Videos"] --> D["save_videos_grid()"]
    D --> B
    
    B --> E{{"Format?"}}
    E -->|"MP4"| F["av.VideoFrame\nEncoder"]
    E -->|"GIF"| G["PIL GIF\nSaver"]
    
    F --> H["Output Video"]
    G --> H
    
    I["Video Path"] --> J["read_frames()"]
    I --> K["get_fps()"]
    
    J --> L["PIL Image\nSequence"]
    K --> M["FPS Value"]
```

Sources: [src/utils/util.py:51-128]()

#### Converting PIL Images to Videos

`save_videos_from_pil()` converts a sequence of PIL images into either an MP4 video or a GIF animation:

- For MP4, it uses the PyAV library with the H.264 codec
- For GIF, it uses PIL's built-in GIF creation capabilities
- Audio can be optionally added to videos (through post-processing)

#### Creating Video Grids

`save_videos_grid()` arranges multiple videos in a grid layout:

- Takes tensor videos in format [batch, channel, time, height, width]
- Rearranges to [time, batch, channel, height, width] to process frame by frame
- Creates grid for each timestep using `torchvision.utils.make_grid`
- Optionally rescales pixel values from [-1,1] to [0,1]
- Saves the resulting grid video

#### Reading Video Frames

`read_frames()` extracts individual frames from a video file:

- Uses PyAV to demux and decode video packets
- Converts frames to PIL Image objects
- Returns a list of PIL Images representing each frame

#### Getting Video FPS

`get_fps()` retrieves the frames per second rate from a video file:

- Opens the video container with PyAV
- Extracts the average rate from the video stream
- Returns the FPS value

Sources: [src/utils/util.py:51-128]()

## Image Processing Utilities

### Face Cropping

The `crop_and_pad()` function performs intelligent face cropping to ensure a square output:

1. Takes an image and rectangle coordinates (x0, y0, x1, y1)
2. Ensures coordinates are within image boundaries
3. Calculates the smallest square that can contain the face
4. Centers the square on the face region
5. Returns the cropped square image and the new coordinates

This function is particularly important for the face animation pipeline as it prepares facial images for processing by the model.

```mermaid
flowchart TD
    A["Input Image\n+ Face Rectangle"] --> B["Validate\nCoordinates"]
    B --> C["Calculate\nCenter Point"]
    C --> D["Create Square\nBounding Box"]
    D --> E["Crop Image\nto Square"]
    E --> F["Return Cropped Image\n+ New Coordinates"]
```

Sources: [src/utils/util.py:131-165]()

## Model Management Utilities

### Checkpoint Management

The `delete_additional_ckpt()` function manages disk space by keeping only a specified number of recent checkpoints:

1. Finds all directories starting with "checkpoint-" in the given path
2. If the number exceeds the specified limit, sorts them by checkpoint number
3. Deletes the oldest checkpoints to maintain only the specified number

This is particularly useful during training to prevent excessive disk usage while preserving recent model states.

Sources: [src/utils/util.py:35-48]()

## Diffusion Step Functions

These utilities support the core diffusion process in the EchoMimic animation pipeline. They handle the mathematical operations needed for the diffusion model's forward and reverse processes.

```mermaid
flowchart TD
    A["Diffusion\nTimestep"] --> B["get_alpha()"]
    B --> C["Alpha Values"]
    
    D["Noisy Images"] --> E["psuedo_velocity_wrt_noisy_and_timestep()"]
    F["Noisy Images (Previous)"] --> E
    G["Alphas Cumprod"] --> E
    H["Timestep"] --> E
    I["Timestep Previous"] --> E
    E --> J["Pseudo Velocity"]
    
    J --> K["origin_by_velocity_and_sample()"]
    D --> K
    G --> K
    H --> K
    K --> L["Predicted Original Sample"]
```

Sources: [src/utils/step_func.py:1-37]()

### Alpha Value Calculation

`get_alpha()` retrieves alpha values from the cumulative product of alphas based on the current timestep. It handles special cases where timestep is less than zero.

### Pseudo-Velocity Calculation

`psuedo_velocity_wrt_noisy_and_timestep()` calculates the pseudo-velocity between two consecutive noisy states in the diffusion process. This is a key component in the denoising diffusion implicit models (DDIM) sampling process.

### Original Sample Prediction

`origin_by_velocity_and_sample()` predicts the original (clean) sample given the current noisy sample and the calculated velocity. This function is used in the reverse diffusion process to gradually denoise the image.

These diffusion utilities work with the DDIMScheduler component mentioned in the [Core Components](#2.1) section to implement the denoising process for generating temporally coherent video frames.

Sources: [src/utils/step_func.py:4-36]()

## Integration with EchoMimic System

The utility functions described above are used throughout the EchoMimic system to support various operations:

1. **Pipeline Integration**: The video processing utilities are used by the [Audio2VideoPipeline](#3.1) and [AudioPose2VideoPipeline](#3.2) to generate the final output videos.

2. **Face Processing**: The image processing utilities support the [Face Detection and Processing](#2.3) component by providing cropping functionality.

3. **Diffusion Process**: The diffusion step functions are integrated with the denoising UNet and diffusion scheduler to implement the core animation generation process.

4. **Configuration Management**: The dynamic module import is used to load configuration settings for the various components of the system.

The utilities form an essential foundation that enables the higher-level components of EchoMimic to function effectively and efficiently.

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [src/models/whisper/audio2feature.py](src/models/whisper/audio2feature.py)

</details>



This document provides detailed instructions for installing EchoMimic, an audio-driven portrait animation system. This guide covers environment setup, dependency installation, and model weight configuration required before running the system. For usage examples after installation, see [Usage Examples](#8).

## System Requirements

EchoMimic has been tested on the following configurations:

| Component | Minimum Requirements |
| --- | --- |
| Operating System | Centos 7.2 / Ubuntu 22.04 |
| CUDA | 11.7+ |
| GPU | NVIDIA V100 (16GB), RTX4090D (24GB), or A100 (80GB) |
| Python | 3.8 / 3.10 / 3.11 |
| Disk Space | ~10GB (including pretrained models) |

Sources: [README.md:150-152]()

## Installation Process Overview

```mermaid
flowchart TD
    A["Download Code Repository"] --> B["Set Up Python Environment"]
    B --> C["Install Dependencies"]
    C --> D["Download ffmpeg"]
    D --> E["Download Pretrained Weights"]
    E --> F["Verify Installation"]
    
    subgraph "Optional Components"
        G["Set Up Web UI"]
    end
    
    F --> G
```

## 1. Download Code Repository

Clone the EchoMimic repository from GitHub:

```bash
git clone https://github.com/antgroup/echomimic
cd echomimic
```

Sources: [README.md:143-146]()

## 2. Python Environment Setup

It's recommended to use a dedicated conda environment:

```bash
conda create -n echomimic python=3.8
conda activate echomimic
```

Sources: [README.md:157-159]()

## 3. Install Dependencies

Install required Python packages using pip:

```bash
pip install -r requirements.txt
```

The key dependencies include:

| Package | Version | Purpose |
| --- | --- | --- |
| torch | >=2.0.1,<=2.2.2 | Deep learning framework |
| torchvision | >=0.15.2,<=0.17.2 | Computer vision utilities |
| torchaudio | >=2.0.2,<=2.2.2 | Audio processing |
| transformers | >=4.38.2 | Base models and tokenizers |
| diffusers | ==0.24.0 | Diffusion model implementations |
| mediapipe | - | Face detection and tracking |
| facenet_pytorch | ==2.5.0 | Face detection |
| ffmpeg-python | ==0.2.0 | Video processing |
| moviepy | ==1.0.3 | Video manipulation |
| einops | ==0.4.1 | Tensor operations |
| omegaconf | ==2.3.0 | Configuration management |
| opencv-python | - | Computer vision utilities |
| gradio | - | Web UI interface |

Sources: [requirements.txt:1-17](), [README.md:162-164]()

## 4. Download ffmpeg

EchoMimic requires ffmpeg for video processing. Download and set up ffmpeg:

1. Download and decompress ffmpeg-static from: https://www.johnvansickle.com/ffmpeg/old-releases/ffmpeg-4.4-amd64-static.tar.xz
2. Set the environment variable to point to the ffmpeg path:

```bash
export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
```

Sources: [README.md:166-170]()

## 5. Download Pretrained Weights

EchoMimic requires several pretrained models that can be downloaded from Hugging Face:

```bash
git lfs install
git clone https://huggingface.co/BadToBest/EchoMimic pretrained_weights
```

The downloaded model weights should be organized as follows:

```mermaid
flowchart TD
    A["pretrained_weights/"] --> B["denoising_unet.pth"]
    A --> C["reference_unet.pth"]
    A --> D["motion_module.pth"]
    A --> E["face_locator.pth"]
    A --> F["sd-vae-ft-mse/"]
    A --> G["sd-image-variations-diffusers/"]
    A --> H["audio_processor/whisper_tiny.pt"]
```

Sources: [README.md:172-198]()

## 6. Model Components and Structure

The EchoMimic system requires several model components that work together:

```mermaid
flowchart TD
    subgraph "EchoMimic Core Models"
        A["denoising_unet.pth"] 
        B["reference_unet.pth"]
        C["motion_module.pth"]
        D["face_locator.pth"]
    end
    
    subgraph "External Models"
        E["sd-vae-ft-mse/"]
        F["sd-image-variations-diffusers/"]
        G["audio_processor/whisper_tiny.pt"]
    end
    
    H["Audio2Feature"] --> G
    
    I["Audio2VideoPipeline"] --> A
    I --> B
    I --> C
    I --> D
    I --> E
    I --> F
    I --> H
    
    J["AudioPose2VideoPipeline"] --> A
    J --> B
    J --> C
    J --> D
    J --> E
    J --> F
    J --> H
```

The models serve the following purposes:

| Model | Purpose |
| --- | --- |
| denoising_unet.pth | Core UNet model for the diffusion denoising process |
| reference_unet.pth | UNet model for processing the reference image |
| motion_module.pth | Module for generating realistic motion between frames |
| face_locator.pth | Model for detecting and tracking faces |
| sd-vae-ft-mse | Variational autoencoder for encoding/decoding images |
| sd-image-variations-diffusers | Base model for image generation |
| whisper_tiny.pt | Audio feature extraction model |

Sources: [README.md:182-198](), [src/models/whisper/audio2feature.py:98-111]()

## 7. Verification

To verify your installation, run one of the inference scripts:

```bash
python -u infer_audio2vid.py
```

This will process the default test cases specified in `./configs/prompts/animation.yaml`.

Sources: [README.md:203-206]()

## 8. Setting Up Web UI (Optional)

EchoMimic provides a web-based graphical interface using Gradio:

```bash
python -u webgui.py --server_port=3000
```

The web UI provides an easy-to-use interface for generating animations without using the command line.

Sources: [README.md:248-252]()

## 9. Troubleshooting Common Issues

### GPU Memory Issues

If you encounter out-of-memory errors on GPUs with less VRAM:
- Try reducing the batch size in configuration files
- Use the accelerated versions of inference scripts:
  ```bash
  python -u infer_audio2vid_acc.py
  ```

### Missing Model Files

If you encounter errors about missing model files:
- Ensure all models are downloaded to the correct location
- Check that the model paths in configuration files match your setup

### Audio Processing Issues

If the system has trouble processing your audio files:
- Ensure audio files are in a supported format (MP3, WAV)
- Check that ffmpeg is properly installed and the path is set correctly

Sources: [README.md:34-35](), [README.md:150-152]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [infer_audio2vid.py](infer_audio2vid.py)
- [infer_audio2vid_pose.py](infer_audio2vid_pose.py)
- [webgui.py](webgui.py)

</details>



This page provides practical examples of how to use EchoMimic, an audio-driven portrait animation system, for different scenarios. It covers both command-line usage and web interface options, with examples for audio-only, pose-only, and combined audio-pose animation generation. For system architecture details, see [System Architecture](#2), and for installation instructions, see [Installation Guide](#7).

## Prerequisites

Before using EchoMimic, ensure you have:

1. Installed the required dependencies (see [Installation Guide](#7))
2. Downloaded the pretrained weights
3. Set up ffmpeg by exporting its path:
   ```bash
   export FFMPEG_PATH=/path/to/ffmpeg-4.4-amd64-static
   ```

## Audio-Driven Animation

### Basic Command Line Usage

The simplest way to generate an animation is using the `infer_audio2vid.py` script, which takes a reference image and audio file as inputs:

```bash
python -u infer_audio2vid.py
```

This uses the default configuration file at `./configs/prompts/animation.yaml`.

Sources: [infer_audio2vid.py:1-53](), [README.md:200-221]()

### Customizing Your Input

To use your own reference image and audio:

1. Edit the configuration file `./configs/prompts/animation.yaml`:
   ```yaml
   test_cases:
     "path/to/your/image":
       - "path/to/your/audio"
   ```

2. Run the inference script:
   ```bash
   python -u infer_audio2vid.py
   ```

The output video will be saved in the `output` directory with the current date and time in the filename.

Sources: [README.md:208-221](), [infer_audio2vid.py:180-182]()

### Audio-Driven Animation Workflow

```mermaid
flowchart TD
    A["Reference Image (.jpg/.png)"] --> |"MTCNN Face Detection"| B["Face Cropping"]
    C["Audio File (.wav/.mp3)"] --> |"Whisper Audio Processing"| D["Audio Features"]
    
    B --> E["Face Mask Generation"]
    B --> F["Audio2VideoPipeline"]
    D --> F
    E --> F
    
    F --> |"Diffusion Process"| G["Generated Video"]
    C --> |"Add Original Audio"| G
    
    subgraph "Configuration Parameters"
        H1["W/H: Image Size"]
        H2["steps: Diffusion Steps"]
        H3["cfg: Guidance Scale"]
        H4["context_frames: Frame Window"]
    end
    
    H1 & H2 & H3 & H4 --> F
```

Sources: [infer_audio2vid.py:54-253]()

## Pose-Controlled Animation

### Audio and Pose Combined Animation

For animations controlled by both audio and facial landmarks:

1. Edit the configuration file `./configs/prompts/animation_pose.yaml`
2. Run the inference script:
   ```bash
   python -u infer_audio2vid_pose.py
   ```

Sources: [README.md:232-237](), [infer_audio2vid_pose.py:1-53]()

### Pose-Only Animation

To create animations driven only by facial poses (without audio sync):

1. Edit `infer_audio2vid_pose.py` to set `draw_mouse=True` (around line 136)
2. Edit `./configs/prompts/animation_pose.yaml` with your inputs
3. Run the inference script:
   ```bash
   python -u infer_audio2vid_pose.py
   ```

Sources: [README.md:238-242](), [infer_audio2vid_pose.py:136]()

### Motion Alignment Between Reference Image and Driving Video

To synchronize motion between a reference image and driving video:

```bash
python -u demo_motion_sync.py
```

Make sure to edit the `driver_video` and `ref_image` paths in the script before running.

Sources: [README.md:224-230]()

### Pose-Controlled Animation Workflow

```mermaid
flowchart TD
    A["Reference Image"] --> |"MTCNN Face Detection"| B["Face Cropping"]
    C["Audio File (.wav)"] --> |"Whisper Audio Processing"| D["Audio Features"]
    E["Pose Data (.pkl)"] --> |"FaceMeshVisualizer"| F["Landmark Visualization"]
    
    B --> G["AudioPose2VideoPipeline"]
    D --> G
    F --> G
    
    G --> |"Diffusion Process"| H["Generated Video"]
    C --> |"Add Original Audio"| H
    
    subgraph "Pipeline Components"
        I1["reference_unet"]
        I2["denoising_unet"]
        I3["vae"]
        I4["face_locator"]
    end
    
    I1 & I2 & I3 & I4 --> G
```

Sources: [infer_audio2vid_pose.py:70-248]()

## Web GUI Interface

EchoMimic provides a user-friendly web interface for those who prefer not to use the command line:

```bash
python -u webgui.py --server_port=3000
```

The interface allows you to:
1. Upload a reference image
2. Upload an audio file
3. Configure generation parameters
4. Generate and preview the output video

Sources: [README.md:246-252](), [webgui.py:203-269]()

### Web GUI Workflow

```mermaid
flowchart TD
    A["Upload Reference Image"] --> D["Gradio UI"]
    B["Upload Audio File"] --> D
    C["Configure Parameters"] --> D
    
    D --> |"process_video() function"| E["Audio2VideoPipeline"]
    
    E --> F["Generated Video"]
    F --> G["Add Audio to Video"]
    G --> H["Download Final Result"]
    
    subgraph "Adjustable Parameters"
        P1["Width/Height"]
        P2["Length"]
        P3["Seed"]
        P4["Face Mask Dilation"]
        P5["CFG/Steps"]
    end
    
    P1 & P2 & P3 & P4 & P5 --> D
```

Sources: [webgui.py:141-202](), [webgui.py:214-227]()

## Key Configuration Parameters

The following table lists important parameters that you can adjust to fine-tune your animations:

| Parameter | Description | Typical Values | Impact |
|-----------|-------------|----------------|--------|
| W, H | Width and height of output video | 512×512 | Higher values increase quality but require more memory |
| L | Maximum length in frames | 240-1200 | Longer videos require more memory and processing time |
| seed | Random seed for reproducibility | Any integer | Same seed produces consistent results |
| facemask_dilation_ratio | Controls face mask size | 0.1 | Higher values include more of the face |
| facecrop_dilation_ratio | Controls face crop area | 0.5 | Higher values include more of the surrounding area |
| context_frames | Number of frames processed together | 12 | Higher values improve temporal consistency |
| context_overlap | Overlap between processed chunks | 3 | Higher values improve transitions between chunks |
| cfg | Classifier-free guidance scale | 2.5 | Higher values increase adherence to audio/pose |
| steps | Number of denoising steps | 30 | More steps increase quality but take longer |
| fps | Frames per second of output video | 24 | Standard for smooth animation |

Sources: [infer_audio2vid.py:53-68](), [infer_audio2vid_pose.py:34-56](), [webgui.py:30-44]()

## Accelerated Inference

For faster generation, EchoMimic provides accelerated pipelines that can improve inference speed by approximately 10x:

```bash
# For audio-only acceleration
python -u infer_audio2vid_acc.py

# For audio+pose acceleration
python -u infer_audio2vid_pose_acc.py
```

The accelerated models can process approximately 240 frames in 50 seconds on a V100 GPU, compared to about 7 minutes with the standard pipelines.

Sources: [README.md:34-35](), [README.md:37-38]()

## Output Files

Generated videos are saved in the `output` directory with the following naming convention:

```
output/YYYYMMDD/HHMM--seed_[SEED]-[WIDTH]x[HEIGHT]/[REF_NAME]_[AUDIO_NAME]_[HEIGHT]x[WIDTH]_[CFG]_[TIME]_withaudio.mp4
```

Two versions of each video are saved:
- Without audio (raw output from the model)
- With audio added (using ffmpeg)

Sources: [infer_audio2vid.py:180-253](), [infer_audio2vid_pose.py:161-248]()

## Common Use Cases

### Speaking Animation (English/Chinese)

Best used for talking head videos, presentations, or virtual assistants:
1. Use a clear frontal reference image
2. Use clean audio with minimal background noise
3. Use the standard audio-driven pipeline (`infer_audio2vid.py`)

### Singing Animation

Optimized for musical performances:
1. Use a well-lit reference image
2. Use high-quality audio recording
3. Consider using a higher cfg value (3.0-3.5) for better lip sync

### Expression Transfer with Landmarks

For transferring facial expressions from one person to another:
1. Use the pose-driven pipeline (`infer_audio2vid_pose.py`)
2. Prepare landmark data from the source video
3. Apply to the target reference image

Sources: [README.md:47-135]()

## Integration with Other Tools

### ComfyUI Integration

EchoMimic can be integrated with ComfyUI:

```bash
# See the ComfyUI EchoMimic repository
# https://github.com/smthemex/ComfyUI_EchoMimic
```

This provides a node-based interface for creating more complex workflows involving EchoMimic.

Sources: [README.md:39-40]()

### Hugging Face and ModelScope Demos

Online demos are available on:
- Hugging Face: https://huggingface.co/spaces/BadToBest/EchoMimic
- ModelScope: https://www.modelscope.cn/studios/BadToBest/BadToBest

These platforms allow you to try EchoMimic without local installation.

Sources: [README.md:18-23](), [README.md:34-37]()