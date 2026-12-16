<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 2 System Architecture · fetched 2026-11-19 -->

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

