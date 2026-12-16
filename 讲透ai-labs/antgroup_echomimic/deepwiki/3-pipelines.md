<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic · page 3 Pipelines · fetched 2026-11-19 -->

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

