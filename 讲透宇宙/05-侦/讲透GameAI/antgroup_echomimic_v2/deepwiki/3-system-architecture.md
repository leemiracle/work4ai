<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/echomimic_v2 · page 3 System Architecture · fetched 2026-11-12 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- configs/prompts/infer_acc.yaml
- src/pipelines/pipeline_echomimicv2_acc.py

</details>



This document provides a comprehensive overview of the EchoMimicV2 system architecture, explaining its major components and how they interact to generate audio-driven semi-body human animations. For specific details on pipeline components, see [Pipeline Components](#3.1), and for usage instructions, see [Usage Guide](#4).

## 1. System Overview

EchoMimicV2 is an audio-driven animation system that generates realistic human animations synchronized with input audio. The system takes three primary inputs:

1. A reference image (static image of the person to animate)
2. An audio file (speech that drives the animation)
3. Pose data (defining the body movements)

These inputs are processed through several specialized neural models to produce a coherent animated video output.

```mermaid
graph TD
    subgraph "Input"
        RefImage["Reference Image"]
        Audio["Audio File"]
        Pose["Pose Data"]
    end

    subgraph "Processing Pipeline"
        Pipeline["EchoMimicV2Pipeline"]
    end

    subgraph "Core Models"
        VAE["VAE Encoder/Decoder"]
        RefUNet["Reference UNet"]
        DenoiseUNet["Denoising UNet"]
        MotionModule["Motion Module"]
        PoseEncoder["Pose Encoder"]
        AudioGuider["Audio Guider"]
    end

    subgraph "Output"
        Animation["Generated Animation"]
    end

    RefImage --> Pipeline
    Audio --> AudioGuider
    AudioGuider --> Pipeline
    Pose --> PoseEncoder
    PoseEncoder --> Pipeline

    Pipeline --> VAE
    Pipeline --> RefUNet
    Pipeline --> DenoiseUNet
    DenoiseUNet --> MotionModule

    Pipeline --> Animation
```

Sources: [README.md:29-44](), [src/pipelines/pipeline_echomimicv2_acc.py:34-73]()

## 2. Core Components Architecture

EchoMimicV2 consists of several key components that work together in a diffusion-based generation process:

```mermaid
graph TD
    subgraph "EchoMimicV2Pipeline"
        direction TB
        RefImgProc["Reference Image Processing"]
        AudioProc["Audio Processing"]
        PoseProc["Pose Processing"]
        Diffusion["Diffusion Process"]
        Decode["Latent Decoding"]
    end

    subgraph "Models"
        VAE["VAE\n(Encode/Decode Images)"]
        RefUNet["Reference UNet\n(Process Reference Image)"]
        DenoiseUNet["Denoising UNet\n(Diffusion Model)"]
        MotionModule["Motion Module\n(Temporal Consistency)"]
        PoseEncoder["Pose Encoder\n(Process Pose Data)"]
        AudioGuider["Audio Guider\n(Process Audio Data)"]
    end

    RefImgProc --> VAE
    RefImgProc --> RefUNet
    
    AudioProc --> AudioGuider
    
    PoseProc --> PoseEncoder
    
    Diffusion --> DenoiseUNet
    DenoiseUNet --> MotionModule
    
    Decode --> VAE
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [configs/prompts/infer_acc.yaml:1-14]()

### 2.1 EchoMimicV2Pipeline

The `EchoMimicV2Pipeline` class serves as the central orchestrator for the entire generation process. It coordinates the flow of data between different models and implements the diffusion process.

Key responsibilities:
- Coordinate data flow between models
- Implement the denoising diffusion process
- Manage reference attention control
- Handle context scheduling for processing video frames

```mermaid
classDiagram
    class EchoMimicV2Pipeline {
        +vae
        +reference_unet
        +denoising_unet
        +audio_guider
        +pose_encoder
        +scheduler
        +__call__(ref_image, audio_path, poses_tensor, ...)
        -decode_latents(latents)
        -prepare_latents(...)
        -interpolate_latents(...)
    }
    
    EchoMimicV2Pipeline --> "1" VAE
    EchoMimicV2Pipeline --> "1" ReferenceUNet
    EchoMimicV2Pipeline --> "1" DenoisingUNet
    EchoMimicV2Pipeline --> "1" AudioGuider
    EchoMimicV2Pipeline --> "1" PoseEncoder
    EchoMimicV2Pipeline --> "1" Scheduler
    EchoMimicV2Pipeline --> "1" ReferenceAttentionControl
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [src/pipelines/pipeline_echomimicv2_acc.py:302-521]()

### 2.2 Model Components

#### VAE Encoder/Decoder

The Variational Autoencoder (VAE) is responsible for:
- Encoding reference images into latent space
- Decoding generated latents back into pixel space for the final video

#### Reference UNet

The Reference UNet processes the reference image to extract appearance information. Key features:
- Captures the person's appearance details from the reference image
- Produces attention maps used to guide the generation process
- Integrates with the Reference Attention Control mechanism

#### Denoising UNet with Motion Module

The Denoising UNet is the core diffusion model that gradually transforms random noise into meaningful content:
- Takes noise and conditioning information as input
- Utilizes attention maps from the Reference UNet
- Incorporates pose and audio features
- Works with the Motion Module to ensure temporal consistency

#### Pose Encoder and Detector

These components handle the pose data:
- Pose Detector extracts pose information from videos
- Pose Encoder transforms raw pose data into features for the generation process

#### Audio Guider/Processor

The Audio Guider processes audio input:
- Extracts features from audio using the Whisper model
- Segments features into chunks that align with video frames
- Provides audio conditioning for the diffusion process

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:34-73](), [configs/prompts/infer_acc.yaml:1-14]()

## 3. Data Flow and Processing

### 3.1 Reference Image Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant IP as ImageProcessor
    participant VAE
    participant RU as ReferenceUNet
    participant RAC as ReferenceAttentionControl

    P->>IP: preprocess(ref_image)
    IP-->>P: ref_image_tensor
    P->>VAE: encode(ref_image_tensor)
    VAE-->>P: ref_image_latents
    P->>RU: forward(ref_image_latents, t=0)
    RU-->>RAC: store attention maps
    RAC-->>P: attention control ready
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:385-394](), [src/pipelines/pipeline_echomimicv2_acc.py:426-434]()

### 3.2 Audio Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant AG as AudioGuider

    P->>AG: audio2feat(audio_path)
    AG-->>P: whisper_feature
    P->>AG: feature2chunks(whisper_feature, fps)
    AG-->>P: whisper_chunks
    P->>P: prepare audio_fea_final tensor
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:360-364]()

### 3.3 Pose Processing

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant PE as PoseEncoder

    P->>P: load poses_tensor from input
    P->>PE: forward(poses_tensor)
    PE-->>P: pose_encoder_tensor
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:381]()

### 3.4 Diffusion Process

The diffusion process is the core of the generation pipeline, gradually transforming random noise into the desired output:

```mermaid
flowchart TD
    subgraph "Diffusion Loop"
        Init["Initialize Random Noise"]
        ContextSelect["Select Context Frames"]
        DenoiseStep["Denoise Step"]
        GuidanceStep["Apply Guidance"]
        UpdateLatents["Update Latents"]
    end

    Init --> ContextSelect
    ContextSelect --> DenoiseStep
    DenoiseStep --> GuidanceStep
    GuidanceStep --> UpdateLatents
    UpdateLatents -->|Next Timestep| ContextSelect
    UpdateLatents -->|Complete| Decode["Decode Latents to Frames"]
```

Key aspects of the diffusion process:
1. Initialize random noise as starting point
2. For each timestep in the diffusion schedule:
   - Select context frames based on the context scheduling strategy
   - Apply the denoising UNet to predict noise
   - Apply classifier-free guidance if enabled
   - Update latents using the scheduler
3. Optionally interpolate latents for smoother results
4. Decode final latents to video frames using the VAE

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:410-507]()

## 4. Inference Architecture

The system offers two primary inference paths: standard and accelerated.

```mermaid
graph TD
    subgraph "Entry Points"
        InferStd["infer.py\n(Standard Inference)"]
        InferAcc["infer_acc.py\n(Accelerated Inference)"]
        GradioApp["app.py\n(Gradio UI)"]
    end

    subgraph "Pipeline Configuration"
        ConfigStd["Standard Pipeline Configuration"]
        ConfigAcc["Accelerated Pipeline Configuration"]
    end

    subgraph "Models"
        StdModels["Standard Models"]
        AccModels["Accelerated Models"]
    end

    InferStd --> ConfigStd
    InferAcc --> ConfigAcc
    GradioApp --> ConfigStd
    
    ConfigStd --> StdModels
    ConfigAcc --> AccModels
    
    StdModels --> Pipeline
    AccModels --> Pipeline
    
    Pipeline --> Output["Generated Animation"]
```

### 4.1 Standard vs. Accelerated Inference

The accelerated inference path offers significantly faster generation (approximately 9x speedup):

| Inference Mode | Processing Time (120 frames) | Models Used |
|----------------|------------------------------|-------------|
| Standard       | ~7 minutes (A100 GPU)        | Standard models |
| Accelerated    | ~50 seconds (A100 GPU)       | Optimized models with acceleration techniques |

The accelerated pipeline uses:
- Optimized model weights (`denoising_unet_acc.pth`, `motion_module_acc.pth`)
- Enhanced latent preparation and processing
- Improved context handling and noise prediction strategies

Sources: [README.md:36-37](), [configs/prompts/infer_acc.yaml:5-8](), [src/pipelines/pipeline_echomimicv2_acc.py:369-379]()

## 5. Key System Processes

### 5.1 Denoising Loop

At the heart of the EchoMimicV2 system is the denoising diffusion process:

```mermaid
sequenceDiagram
    participant P as Pipeline
    participant S as Scheduler
    participant DU as DenoisingUNet
    participant RAC as ReferenceAttentionControl

    P->>S: set_timesteps(num_inference_steps)
    S-->>P: timesteps
    
    loop For each timestep t
        P->>P: Select context frames
        P->>P: Prepare latent_model_input
        P->>P: Prepare audio_latents and pose_latents
        P->>S: scale_model_input(latent_model_input, t)
        S-->>P: scaled_input
        P->>DU: forward(scaled_input, t, audio_cond_fea, face_musk_fea)
        DU->>RAC: Apply reference attention
        DU-->>P: noise_prediction
        P->>P: Process noise prediction
        P->>S: step(noise_pred, t, latents)
        S-->>P: updated_latents
    end
```

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:410-505]()

### 5.2 Context Scheduling

The system uses context scheduling to manage processing of video frames:

```mermaid
flowchart TD
    CS["Context Scheduler"]
    CQ["Context Queue"]
    
    CS -->|"Generate frame indices"| CQ
    
    subgraph "Strategies"
        US["Uniform\n(Evenly spaced frames)"]
        LS["Linear\n(Linearly increasing context)"]
        ES["Exponential\n(Exponentially growing context)"]
    end
    
    CS --> US
    CS --> LS
    CS --> ES
```

The context scheduler determines which frames to process in each denoising step, allowing for efficient processing of the entire video sequence. The default strategy is uniform scheduling.

Sources: [src/pipelines/pipeline_echomimicv2_acc.py:395-408](), [src/pipelines/context.py]() (implied from code references)

## 6. Integration with Weights and Models

EchoMimicV2 integrates several pre-trained models:

| Component | Model File | Purpose |
|-----------|------------|---------|
| Denoising UNet | `denoising_unet.pth` / `denoising_unet_acc.pth` | Core diffusion model |
| Reference UNet | `reference_unet.pth` | Process reference image |
| Motion Module | `motion_module.pth` / `motion_module_acc.pth` | Ensure temporal consistency |
| Pose Encoder | `pose_encoder.pth` | Process pose data |
| VAE | `sd-vae-ft-mse` | Image encoding/decoding |
| Audio Processor | `audio_processor/tiny.pt` (Whisper) | Extract audio features |

The system uses these pre-trained weights to enable high-quality generation without requiring retraining.

Sources: [configs/prompts/infer_acc.yaml:1-14](), [README.md:197-211]()

## Summary

The EchoMimicV2 system architecture represents a sophisticated approach to audio-driven animation generation. By combining specialized neural models for image processing, audio processing, and pose handling within a diffusion-based pipeline, the system achieves high-quality, realistic animations synchronized with input audio. The architecture supports both standard and accelerated inference paths, providing flexibility for different use cases and computational resources.

---

