# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- requirements.txt

</details>



LatentSync is an end-to-end lip-sync framework based on audio-conditioned latent diffusion models. This document provides a comprehensive overview of the system's purpose, architecture, and key components, serving as an entry point to understanding how LatentSync works.

For detailed information about specific components, refer to the respective wiki pages on [System Architecture](#2), [Data Preprocessing Pipeline](#4), [Training](#5), or [Inference](#6).

## Purpose and Scope

LatentSync addresses the challenge of lip synchronization in videos by utilizing a novel approach that leverages latent diffusion models conditioned on audio features. Unlike previous diffusion-based lip-sync methods that rely on pixel-space diffusion or two-stage generation with intermediate motion representations, LatentSync directly models complex audio-visual correlations in the latent space.

The system can generate natural and accurate lip movements that synchronize with input audio across various scenarios, including different languages, speaking styles, and visual contexts (both real humans and animated characters).

Sources: [README.md:16-18]()

## Core Concepts

LatentSync is built upon three fundamental concepts:

1. **Latent Diffusion**: Operating in the latent space rather than pixel space, making the model more efficient and effective
2. **Audio Conditioning**: Using audio features to guide the generation of synchronized lip movements
3. **End-to-End Generation**: Directly producing synchronized video without intermediate representations

```mermaid
flowchart LR
    subgraph "LatentSync Core Concepts"
        direction TB
        L1["Latent Diffusion"] --> |"More efficient than pixel-space"| E1["End-to-End Generation"]
        A1["Audio Conditioning"] --> |"Guides lip movement"| E1
        E1 --> |"No intermediate representations"| O1["Synchronized Output"]
    end
```

Sources: [README.md:18-19](), [README.md:22-26]()

## System Architecture

LatentSync's architecture integrates several key technologies to achieve high-quality lip synchronization:

```mermaid
flowchart TB
    subgraph "LatentSync Architecture"
        direction TB
        A["Input Audio"] --> W["Whisper Encoder"]
        V["Input Video"] --> I["ImageProcessor"]
        
        W --> |"Audio Embeddings"| U["UNet3DConditionModel"]
        I --> |"Reference Frame"| U
        I --> |"Masked Frames"| U
        
        U --> |"Denoised Latents"| VAE["AutoencoderKL Decoder"]
        VAE --> |"Generated Frames"| O["Synchronized Video"]
    end
```

The architecture employs:
- **Whisper-based Audio Encoder**: Converts audio into embeddings that condition the diffusion process
- **U-Net with Cross-Attention**: Processes the noised latents combined with audio embeddings
- **VAE (AutoencoderKL)**: Encodes and decodes between pixel space and latent space
- **Image Processing Pipeline**: Handles face detection, alignment, and transformation

Sources: [README.md:22-26]()

## Key Components

### U-Net 3D Conditional Model

The core generation component in LatentSync is the UNet3DConditionModel, which is responsible for the denoising process in the latent space. It takes noised latents as input along with audio embeddings as conditional information and produces denoised latents that represent synchronized lip movements.

### Audio Encoder (Whisper)

LatentSync uses the Whisper model to convert audio melspectrograms into rich audio embeddings, which are then integrated into the U-Net via cross-attention layers. This component enables the model to understand the audio content and generate corresponding lip movements.

### Variational Autoencoder (VAE)

The AutoencoderKL component encodes video frames into the latent space and decodes the generated latents back to pixel space. This enables the model to work efficiently in a compressed representation space.

### Image Processing Pipeline

This subsystem handles face detection, alignment, and affine transformation of the input video frames, ensuring that faces are properly processed before entering the model pipeline.

### Training Loss Components

During training, LatentSync utilizes several loss functions:
- **Reconstruction Loss**: Ensures pixel-level accuracy
- **Perceptual Loss (LPIPS)**: Captures visual quality
- **SyncNet Loss**: Ensures audio-visual synchronization
- **TREPA Loss**: Addresses temporal consistency

```mermaid
graph TD
    subgraph "LatentSync Component Relationships"
        direction TB
        LipsyncPipeline["LipsyncPipeline"] --> UNet["UNet3DConditionModel"]
        LipsyncPipeline --> VAE["AutoencoderKL"]
        LipsyncPipeline --> Audio2Feature["Audio Encoder (Whisper)"]
        LipsyncPipeline --> ImageProcessor["ImageProcessor"]
        
        ImageProcessor --> FaceDetection["Face Detection"]
        ImageProcessor --> AffineTransform["Affine Transform"]
        
        UNetTraining["UNetTraining"] --> UNet
        SyncNetTraining["SyncNetTraining"] --> SyncNet["StableSyncNet"]
        
        SyncNet --> |"Provides supervision"| UNetTraining
    end
```

Sources: [README.md:22-26](), [README.md:150-152]()

## Data Flow During Inference

The following diagram illustrates how data flows through the LatentSync system during inference:

```mermaid
flowchart TD
    VideoInput["Input Video"] --> ImageProcessor["ImageProcessor"]
    AudioInput["Input Audio"] --> Audio2Feature["Audio2Feature (Whisper)"]
    
    ImageProcessor --> FaceDetection["FaceDetection"]
    FaceDetection --> AffineTransform["AffineTransformation"]
    AffineTransform --> ProcessedFrames["ProcessedFrames"]
    
    ProcessedFrames --> VAEEncode["VAE.encode()"]
    
    Audio2Feature --> AudioFeatures["AudioEmbeddings"]
    
    VAEEncode --> NoisedLatents["NoisedLatents"]
    NoisedLatents --> UNet["UNet3DConditionModel"]
    AudioFeatures --> UNet
    
    UNet --> DenoisedLatents["DenoisedLatents"]
    DenoisedLatents --> VAEDecode["VAE.decode()"]
    
    VAEDecode --> SynchronizedFace["SynchronizedFace"]
    SynchronizedFace --> InverseAffine["InverseAffineTransform"]
    
    InverseAffine --> RestoreSurroundings["RestoreOriginalSurroundings"]
    RestoreSurroundings --> FinalVideo["FinalVideo"]
    
    AudioInput --> MuxAudioVideo["MuxAudioWithVideo"]
    FinalVideo --> MuxAudioVideo
    
    MuxAudioVideo --> OutputVideo["OutputSynchronizedVideo"]
```

The process flows as follows:
1. Input video frames undergo face detection and affine transformation
2. The processed frames are encoded into latent space by the VAE
3. Input audio is processed by Whisper to extract audio embeddings
4. The UNet denoises the latents conditioned on audio embeddings
5. Denoised latents are decoded back to pixel space by the VAE
6. The generated face is transformed back and integrated with the original video
7. The final video is combined with the original audio

Sources: [README.md:105-114](), [README.md:116-128]()

## Data Processing Pipeline

Before training or using LatentSync effectively, input data must be processed through a comprehensive pipeline:

```mermaid
flowchart LR
    RawVideos["Raw Video Dataset"] --> RemoveBroken["RemoveBrokenFiles"]
    RemoveBroken --> ResampleVideo["ResampleVideoAndAudio"]
    ResampleVideo --> SceneDetection["SceneDetection"]
    SceneDetection --> SplitSegments["SplitIntoSegments"]
    SplitSegments --> FaceAlignment["FaceAlignment"]
    FaceAlignment --> SyncFilter["SyncConfidenceFilter"]
    SyncFilter --> AdjustAVOffset["AdjustAudioVisualOffset"]
    AdjustAVOffset --> QualityFilter["VisualQualityFilter"]
    QualityFilter --> ProcessedVideos["ProcessedHighQualityVideos"]
```

The pipeline includes:
1. Removing broken files
2. Resampling video to 25 FPS and audio to 16000 Hz
3. Detecting scene changes using PySceneDetect
4. Splitting videos into 5-10 second segments
5. Aligning and transforming faces using face-alignment
6. Filtering videos with low sync confidence scores
7. Adjusting audio-visual offset to ensure synchronization
8. Filtering videos with low visual quality using hyperIQA

Sources: [README.md:129-146]()

## Versions and Updates

LatentSync has evolved through multiple versions, with the latest being LatentSync 1.5, which includes improvements such as:

1. Enhanced temporal consistency through the addition of temporal layers
2. Improved performance on Chinese videos
3. Reduced VRAM requirements (20 GB for training) through various optimizations

For more details on version-specific updates, see [Version History and Updates](#12).

Sources: [README.md:12-14]()

## Usage Scenarios

LatentSync can be used in various scenarios:

| Scenario | Description |
|----------|-------------|
| Dubbing | Synchronizing lip movements with translated or dubbed audio |
| Animation | Creating realistic lip movements for animated characters |
| Video Production | Fixing sync issues in existing video content |
| Content Creation | Creating realistic talking head videos from still images and audio |

The system supports two primary inference methods:
- **Gradio Web Interface**: For interactive usage with a visual interface
- **Command Line Interface**: For batch processing and integration with other tools

Both inference methods require approximately 7.8 GB of VRAM.

Sources: [README.md:104-106](), [README.md:108-114](), [README.md:116-128]()

## Relation to Other Components

The Overview serves as an entry point to understanding LatentSync. For more detailed information on specific aspects of the system, refer to:

- [System Architecture](#2) for detailed architecture information
- [Data Preprocessing Pipeline](#4) for comprehensive data preparation procedures
- [Training](#5) for details on training U-Net and SyncNet models
- [Inference](#6) for guidance on using the trained models
- [Image Processing Subsystem](#7) for details on face detection and transformation
- [Audio Processing Subsystem](#8) for information on audio feature extraction

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- latentsync/pipelines/lipsync_pipeline.py
- scripts/inference.py

</details>



This document explains the high-level architecture of LatentSync, including the main components and how they work together to perform audio-driven lip-sync video generation. The system is built around a latent diffusion model approach that directly models audio-visual correlations without intermediate motion representations.

For specific implementation details of individual components, see [Core Components](#2.1). For understanding how data moves through the system during processing, see [Data Flow](#2.2). For training-specific architecture details, see [Training](#5). For inference usage patterns, see [Inference](#6).

## Architecture Overview

LatentSync follows a modular architecture centered around a diffusion pipeline that processes video and audio inputs to generate lip-synchronized output videos. The system operates primarily in latent space for efficiency, using a VAE to encode/decode between pixel and latent representations.

```mermaid
graph TB
    subgraph "Input Processing"
        VI["Video Input"] --> FD["Face Detection & Alignment<br/>ImageProcessor"]
        AI["Audio Input"] --> AF["Audio Feature Extraction<br/>Audio2Feature"]
        MASK["Fixed Mask<br/>mask.png"] --> IP["Image Processing"]
        FD --> IP
    end
    
    subgraph "Core Pipeline Components"
        VAE_ENC["VAE Encoder<br/>AutoencoderKL"] --> LATENT["Latent Space<br/>64x64 or 128x128"]
        AF --> WHISPER["Whisper Embeddings<br/>384 or 768 dim"]
        WHISPER --> UNET["UNet3DConditionModel<br/>Cross-Attention"]
        LATENT --> UNET
        UNET --> SCHEDULER["DDIMScheduler<br/>Diffusion Process"]
        SCHEDULER --> VAE_DEC["VAE Decoder<br/>AutoencoderKL"]
    end
    
    subgraph "Output Processing"
        VAE_DEC --> RESTORE["Face Restoration<br/>& Video Assembly"]
        RESTORE --> OUTPUT["Lip-Synced Video"]
    end
    
    subgraph "Orchestration"
        PIPELINE["LipsyncPipeline<br/>DiffusionPipeline"] --> IP
        PIPELINE --> VAE_ENC
        PIPELINE --> AF
        PIPELINE --> UNET
        PIPELINE --> SCHEDULER
        PIPELINE --> VAE_DEC
        PIPELINE --> RESTORE
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:43-115](), [scripts/inference.py:27-102](), [README.md:20-28]()

## Core Component Architecture

The system's core components are organized around the `LipsyncPipeline` class, which coordinates several specialized models and processors:

```mermaid
graph TB
    subgraph "LipsyncPipeline Class"
        PIPELINE["LipsyncPipeline<br/>__init__()"] --> VAE_COMP["vae: AutoencoderKL"]
        PIPELINE --> AUDIO_COMP["audio_encoder: Audio2Feature"]
        PIPELINE --> UNET_COMP["unet: UNet3DConditionModel"]
        PIPELINE --> SCHED_COMP["scheduler: DDIMScheduler"]
    end
    
    subgraph "VAE Operations"
        VAE_COMP --> ENCODE["encode()<br/>pixel → latent"]
        VAE_COMP --> DECODE["decode()<br/>latent → pixel"]
        VAE_COMP --> SCALE["scaling_factor: 0.18215<br/>shift_factor: 0"]
    end
    
    subgraph "Audio Processing"
        AUDIO_COMP --> AUDIO2FEAT["audio2feat()<br/>WAV → embeddings"]
        AUDIO_COMP --> FEAT2CHUNKS["feature2chunks()<br/>embeddings → chunks"]
        AUDIO_COMP --> WHISPER_MODEL["Whisper Model<br/>tiny.pt or small.pt"]
    end
    
    subgraph "UNet Architecture"
        UNET_COMP --> CROSS_ATTN["Cross-Attention Layers<br/>Audio Conditioning"]
        UNET_COMP --> MOTION_MOD["Motion Modules<br/>Temporal Attention"]
        UNET_COMP --> CHANNELS["Input Channels: 13<br/>latent + mask + ref"]
    end
    
    subgraph "Scheduler Operations"
        SCHED_COMP --> TIMESTEPS["set_timesteps()"]
        SCHED_COMP --> STEP["step()<br/>noise prediction"]
        SCHED_COMP --> SCALE_INPUT["scale_model_input()"]
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:46-115](), [scripts/inference.py:41-74](), [latentsync/models/unet.py]()

## Data Flow Architecture

The data processing flow follows a structured pipeline from input media to final output, with distinct processing paths for video and audio that converge in the diffusion process:

```mermaid
graph TD
    subgraph "Input Stage"
        VIDEO_IN["video_path"] --> READ_VIDEO["read_video()<br/>→ video_frames"]
        AUDIO_IN["audio_path"] --> READ_AUDIO["read_audio()<br/>→ audio_samples"]
    end
    
    subgraph "Preprocessing Stage"
        READ_VIDEO --> LOOP_VIDEO["loop_video()<br/>handle audio/video length"]
        LOOP_VIDEO --> AFFINE_TRANSFORM["affine_transform_video()<br/>→ faces, boxes, matrices"]
        READ_AUDIO --> AUDIO2FEAT["audio2feat()<br/>→ whisper_feature"]
        AUDIO2FEAT --> FEAT2CHUNKS["feature2chunks()<br/>→ whisper_chunks"]
    end
    
    subgraph "Latent Preparation"
        AFFINE_TRANSFORM --> PREPARE_MASKS["prepare_masks_and_masked_images()<br/>→ ref_pixel, masked_pixel, masks"]
        PREPARE_MASKS --> MASK_LATENTS["prepare_mask_latents()<br/>→ mask_latents, masked_image_latents"]
        PREPARE_MASKS --> IMAGE_LATENTS["prepare_image_latents()<br/>→ ref_latents"]
        NOISE_INIT["prepare_latents()<br/>→ initial noise"] --> LATENTS["latents"]
    end
    
    subgraph "Diffusion Loop"
        FEAT2CHUNKS --> AUDIO_EMBEDS["audio_embeds"]
        LATENTS --> UNET_INPUT["unet_input<br/>concat all latents"]
        MASK_LATENTS --> UNET_INPUT
        IMAGE_LATENTS --> UNET_INPUT
        UNET_INPUT --> UNET_FORWARD["unet(input, t, audio_embeds)<br/>→ noise_pred"]
        UNET_FORWARD --> SCHEDULER_STEP["scheduler.step()<br/>→ denoised latents"]
        SCHEDULER_STEP --> LATENTS
    end
    
    subgraph "Output Stage"
        SCHEDULER_STEP --> DECODE_LATENTS["decode_latents()<br/>→ decoded_latents"]
        DECODE_LATENTS --> PASTE_BACK["paste_surrounding_pixels_back()<br/>→ combined_pixel_values"]
        PASTE_BACK --> RESTORE_VIDEO["restore_video()<br/>→ out_frames"]
        RESTORE_VIDEO --> WRITE_VIDEO["write_video()<br/>→ final output"]
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:312-478](), [latentsync/pipelines/lipsync_pipeline.py:364-370](), [latentsync/pipelines/lipsync_pipeline.py:424-458]()

## Training vs Inference Architecture

The system architecture adapts between training and inference modes with different component configurations and data flows:

### Training Architecture

```mermaid
graph TB
    subgraph "Training Components"
        TRAIN_DATA["Training Dataset<br/>high_visual_quality/"] --> DATALOADER["DataLoader"]
        AUDIO_CACHE["Audio Cache<br/>embeddings & mel"] --> DATALOADER
        DATALOADER --> BATCH["Training Batch"]
    end
    
    subgraph "Model Training"
        BATCH --> UNET_TRAIN["UNet3DConditionModel<br/>training mode"]
        BATCH --> SYNCNET["StableSyncNet<br/>supervision"]
        UNET_TRAIN --> FORWARD["Forward Pass<br/>noise prediction"]
        FORWARD --> LOSSES["Loss Computation"]
    end
    
    subgraph "Loss Functions"
        LOSSES --> RECON_LOSS["Reconstruction Loss"]
        LOSSES --> PERCEPTUAL_LOSS["LPIPS Loss"]
        LOSSES --> SYNC_LOSS["SyncNet Loss"]
        LOSSES --> TREPA_LOSS["TREPA Loss"]
    end
    
    subgraph "Training Stages"
        STAGE1["Stage 1<br/>Basic Training"] --> STAGE2["Stage 2<br/>+ Motion Modules<br/>+ Supervision"]
        STAGE2 --> CHECKPOINT["Model Checkpoint<br/>latentsync_unet.pt"]
    end
```

### Inference Architecture

```mermaid
graph TB
    subgraph "Inference Components"
        CHECKPOINT_LOAD["Checkpoint Loading<br/>latentsync_unet.pt"] --> UNET_INFER["UNet3DConditionModel<br/>eval mode"]
        WHISPER_LOAD["Whisper Model<br/>tiny.pt or small.pt"] --> AUDIO_ENC["Audio2Feature"]
        VAE_LOAD["VAE Model<br/>sd-vae-ft-mse"] --> VAE_INFER["AutoencoderKL"]
    end
    
    subgraph "Pipeline Assembly"
        UNET_INFER --> PIPELINE_INFER["LipsyncPipeline<br/>inference mode"]
        AUDIO_ENC --> PIPELINE_INFER
        VAE_INFER --> PIPELINE_INFER
        SCHEDULER_INFER["DDIMScheduler"] --> PIPELINE_INFER
    end
    
    subgraph "Inference Execution"
        PIPELINE_INFER --> CALL_METHOD["__call__()<br/>main inference"]
        CALL_METHOD --> DENOISING["Denoising Loop<br/>num_inference_steps"]
        DENOISING --> OUTPUT_GEN["Output Generation"]
    end
```

**Sources:** [scripts/inference.py:27-102](), [scripts/train_unet.py](), [README.md:156-177]()

## Configuration Architecture

The system uses a hierarchical configuration system that separates model architecture, training parameters, and data specifications:

| Configuration Type | File Path | Purpose |
|-------------------|-----------|---------|
| Model Architecture | `configs/unet/stage*.yaml` | UNet structure, dimensions, attention layers |
| Training Parameters | Training config sections | Learning rates, batch sizes, loss weights |
| Data Specifications | Data config sections | Resolution, frame counts, file paths |
| Inference Settings | Runtime arguments | Guidance scale, inference steps, device settings |

**Sources:** [configs/unet/](), [scripts/inference.py:105-120](), [README.md:170-177]()

## Memory and Performance Architecture

The system implements several optimization strategies for different hardware configurations:

```mermaid
graph TB
    subgraph "Memory Optimization"
        VAE_SLICING["VAE Slicing<br/>enable_vae_slicing()"] --> MEMORY_REDUCTION["Reduced VRAM Usage"]
        EFFICIENT_CONFIG["stage2_efficient.yaml<br/>20 GB VRAM"] --> CONSUMER_GPU["Consumer GPU Support"]
        DEEPCACHE["DeepCache Integration<br/>cache_interval=3"] --> SPEED_UP["Inference Speedup"]
    end
    
    subgraph "Resolution Scaling"
        RES_256["256x256 Resolution<br/>LatentSync 1.5"] --> VRAM_8GB["8 GB VRAM"]
        RES_512["512x512 Resolution<br/>LatentSync 1.6"] --> VRAM_18GB["18 GB VRAM"]
    end
    
    subgraph "Training Scaling"
        STAGE1_TRAIN["Stage 1 Training"] --> VRAM_23GB["23 GB VRAM"]
        STAGE2_TRAIN["Stage 2 Training"] --> VRAM_30GB["30 GB VRAM"]
        STAGE2_512["Stage 2 @ 512x512"] --> VRAM_55GB["55 GB VRAM"]
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:121-125](), [scripts/inference.py:77-80](), [README.md:108-112](), [README.md:170-177]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/changelog_v1.5.md
- docs/syncnet_arch.md
- latentsync/models/stable_syncnet.py
- latentsync/pipelines/lipsync_pipeline.py
- scripts/train_unet.py

</details>



This document describes the main architectural components of the LatentSync system and their relationships. It covers the core classes, models, and their interactions within the lip-sync generation pipeline.

For information about training these components, see [UNet Training](#5.1). For details on the data preprocessing pipeline, see [Data Preprocessing Pipeline](#4). For inference usage, see [Inference](#6).

## Overview

The LatentSync system consists of several key components that work together to generate lip-synced videos. The central orchestrator is the `LipsyncPipeline` class, which coordinates multiple specialized models including a 3D UNet for video generation, a Whisper-based audio encoder, a VAE for latent space operations, and a SyncNet for audio-visual synchronization.

## Core Pipeline Architecture

The following diagram shows the main components and their relationships in the LatentSync system:

```mermaid
graph TB
    subgraph "LipsyncPipeline"
        LP[LipsyncPipeline<br/>Main Orchestrator]
    end
    
    subgraph "Generative Models"
        UNET[UNet3DConditionModel<br/>3D Video Generation]
        VAE[AutoencoderKL<br/>Pixel↔Latent Space]
        SCHEDULER[DDIMScheduler<br/>Diffusion Process]
    end
    
    subgraph "Audio Processing"
        AUDIO_ENC[Audio2Feature<br/>Whisper-based Encoder]
        AUDIO_CACHE[Audio Cache<br/>Feature Storage]
    end
    
    subgraph "Visual Processing"
        IMG_PROC[ImageProcessor<br/>Face Processing]
        FACE_RESTORE[Face Restoration<br/>Video Assembly]
    end
    
    subgraph "Synchronization"
        SYNCNET[StableSyncNet<br/>Audio-Visual Sync]
        SYNC_EVAL[SyncNetEval<br/>Evaluation Model]
    end
    
    LP --> UNET
    LP --> VAE
    LP --> AUDIO_ENC
    LP --> SCHEDULER
    LP --> IMG_PROC
    
    UNET --> SCHEDULER
    AUDIO_ENC --> AUDIO_CACHE
    IMG_PROC --> FACE_RESTORE
    
    SYNCNET --> SYNC_EVAL
    SYNCNET --> UNET
```

Sources: [latentsync/pipelines/lipsync_pipeline.py:43-115](), [scripts/train_unet.py:40-50]()

## Component Details

### LipsyncPipeline

The `LipsyncPipeline` is the main orchestrator that inherits from `DiffusionPipeline` and coordinates all other components during inference.

| Property | Description | Type |
|----------|-------------|------|
| `vae` | VAE model for latent space operations | `AutoencoderKL` |
| `audio_encoder` | Whisper-based audio feature extractor | `Audio2Feature` |
| `unet` | 3D UNet for video generation | `UNet3DConditionModel` |
| `scheduler` | Diffusion scheduler for denoising | Various scheduler types |
| `vae_scale_factor` | Downsampling factor for VAE | `int` |

Key methods include:
- `__call__()`: Main inference method that processes video and audio inputs
- `decode_latents()`: Converts latent representations back to pixel space
- `prepare_latents()`: Initializes noise for diffusion process
- `loop_video()`: Handles video looping when audio is longer than video

Sources: [latentsync/pipelines/lipsync_pipeline.py:43-120]()

### UNet3DConditionModel

The core generative model that performs 3D video generation with audio conditioning. This model extends standard 2D diffusion models with temporal layers and audio cross-attention mechanisms.

Key configuration parameters:
- `sample_size`: Resolution of the generated video (typically 64 for 512x512 output)
- `in_channels`: Input channel count (13 channels: 4 latent + 1 mask + 4 masked + 4 reference)
- `cross_attention_dim`: Audio feature dimension (384 for Whisper-tiny, 768 for Whisper-small)
- `add_audio_layer`: Whether to include audio conditioning layers
- `use_motion_module`: Whether to include temporal attention layers

Sources: [scripts/train_unet.py:126-130](), [latentsync/models/unet.py]()

### AutoencoderKL (VAE)

The Variational Autoencoder handles conversion between pixel space and latent space representations. LatentSync uses the Stability AI VAE with specific configuration:

```mermaid
graph LR
    PIXEL[Pixel Space<br/>256x256x3] --> VAE_ENC[VAE Encoder]
    VAE_ENC --> LATENT[Latent Space<br/>32x32x4]
    LATENT --> VAE_DEC[VAE Decoder]
    VAE_DEC --> PIXEL_OUT[Reconstructed<br/>256x256x3]
    
    subgraph "VAE Configuration"
        SCALE[scaling_factor: 0.18215]
        SHIFT[shift_factor: 0]
        CHANNELS[latent_channels: 4]
    end
```

The VAE operates with:
- `scaling_factor`: 0.18215 for proper latent space scaling
- `shift_factor`: 0 (no shift applied)
- `vae_scale_factor`: 8 (8x downsampling from pixel to latent)

Sources: [scripts/train_unet.py:95-101](), [latentsync/pipelines/lipsync_pipeline.py:117]()

### Audio2Feature

The audio processing component uses Whisper models to extract audio features for conditioning the video generation process.

| Component | Description | File Path |
|-----------|-------------|-----------|
| Model Path | Whisper checkpoint location | `checkpoints/whisper/tiny.pt` or `small.pt` |
| Feature Dimension | Audio embedding size | 384 (tiny) or 768 (small) |
| Cache Directory | Cached audio embeddings | Configurable cache location |
| Frame Alignment | Audio-video synchronization | 25 FPS video, 16kHz audio |

Key methods:
- `audio2feat()`: Converts audio file to feature array
- `feature2chunks()`: Segments features into frame-aligned chunks
- `crop_overlap_audio_window()`: Extracts windowed audio features

Sources: [latentsync/whisper/audio2feature.py](), [scripts/train_unet.py:111-124]()

### StableSyncNet

The synchronization component ensures audio-visual alignment through a dual-encoder architecture:

```mermaid
graph TB
    subgraph "StableSyncNet Architecture"
        AUDIO_INPUT[Audio Input<br/>Mel Spectrogram] --> AUDIO_ENC[DownEncoder2D<br/>Audio Branch]
        VIDEO_INPUT[Video Input<br/>Pixel/Latent Frames] --> VISUAL_ENC[DownEncoder2D<br/>Visual Branch]
        
        AUDIO_ENC --> AUDIO_EMBED[Audio Embeddings<br/>Normalized]
        VISUAL_ENC --> VISUAL_EMBED[Visual Embeddings<br/>Normalized]
        
        AUDIO_EMBED --> COSINE[Cosine Similarity<br/>Loss Computation]
        VISUAL_EMBED --> COSINE
    end
    
    subgraph "DownEncoder2D Components"
        RESNET[ResnetBlock2D<br/>Convolution + Normalization]
        ATTN[AttentionBlock2D<br/>Self-Attention]
        DOWNSAMPLE[Downsampling<br/>Configurable Factors]
    end
```

The encoder architecture is highly configurable through:
- `block_out_channels`: Channel progression through layers
- `downsample_factors`: Spatial downsampling at each layer
- `attn_blocks`: Whether to include attention at each layer
- `dropout`: Regularization rate

Sources: [latentsync/models/stable_syncnet.py:28-63](), [docs/syncnet_arch.md:1-27]()

### ImageProcessor

Handles face detection, alignment, and restoration operations for video processing.

Key functionality:
- Face detection and landmark extraction
- Affine transformation for face alignment
- Mask application for mouth region focus
- Face restoration and video assembly

The component uses a fixed mask (`mask.png`) to focus lip-sync generation on the mouth region while preserving surrounding facial features.

Sources: [latentsync/utils/image_processor.py](), [latentsync/pipelines/lipsync_pipeline.py:252-279]()

## Component Initialization Flow

The following diagram shows how components are initialized and connected during system startup:

```mermaid
graph TD
    CONFIG[Config Files<br/>YAML Configuration] --> INIT_START[System Initialization]
    
    INIT_START --> LOAD_VAE[Load AutoencoderKL<br/>stabilityai/sd-vae-ft-mse]
    INIT_START --> LOAD_SCHEDULER[Load DDIMScheduler<br/>configs/scheduler]
    INIT_START --> LOAD_WHISPER[Load Audio2Feature<br/>checkpoints/whisper/*.pt]
    INIT_START --> LOAD_UNET[Load UNet3DConditionModel<br/>with pretrained weights]
    INIT_START --> LOAD_SYNCNET[Load StableSyncNet<br/>optional for training]
    
    LOAD_VAE --> SET_VAE_CONFIG[Set VAE Configuration<br/>scaling_factor: 0.18215]
    LOAD_WHISPER --> SET_AUDIO_CONFIG[Set Audio Configuration<br/>cache_dir, num_frames]
    LOAD_UNET --> SET_UNET_CONFIG[Set UNet Configuration<br/>cross_attention_dim]
    
    SET_VAE_CONFIG --> CREATE_PIPELINE[Create LipsyncPipeline]
    SET_AUDIO_CONFIG --> CREATE_PIPELINE
    SET_UNET_CONFIG --> CREATE_PIPELINE
    LOAD_SCHEDULER --> CREATE_PIPELINE
    
    CREATE_PIPELINE --> REGISTER_MODULES[Register Components<br/>pipeline.register_modules]
    REGISTER_MODULES --> READY[System Ready<br/>for Training/Inference]
```

Sources: [scripts/train_unet.py:93-147](), [latentsync/pipelines/lipsync_pipeline.py:110-115]()

## Component Interactions During Inference

The components work together in a coordinated sequence during video generation:

1. **Input Processing**: `ImageProcessor` handles face detection and alignment
2. **Audio Feature Extraction**: `Audio2Feature` processes audio using Whisper
3. **Latent Preparation**: `VAE` encodes video frames to latent space
4. **Diffusion Process**: `UNet3DConditionModel` generates new latent frames conditioned on audio
5. **Decoding**: `VAE` converts latents back to pixel space
6. **Video Assembly**: `ImageProcessor` restores faces and assembles final video

This coordinated workflow enables high-quality lip-sync generation while maintaining temporal consistency and audio-visual synchronization.

Sources: [latentsync/pipelines/lipsync_pipeline.py:312-478]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- latentsync/data/syncnet_dataset.py
- latentsync/data/unet_dataset.py
- latentsync/pipelines/lipsync_pipeline.py

</details>



## Purpose and Scope

This document describes how data flows through the LatentSync system, covering the movement and transformation of data from raw input files to final lip-synced video output. It includes both training and inference data flows, data format transformations, and the key processing stages involved.

For information about the individual system components, see [Core Components](#2.1). For specific training procedures, see [Training](#5). For inference configuration, see [Inference](#6).

## Overall Data Flow Architecture

The LatentSync system processes data through three main pipelines: preprocessing, training, and inference. Each pipeline handles different data types and transformations.

```mermaid
graph TB
    subgraph "Input Data"
        VideoFiles["Video Files<br/>(.mp4)"]
        AudioFiles["Audio Files<br/>(.wav)"]
        RawDatasets["Raw Video Datasets"]
    end
    
    subgraph "Preprocessing Pipeline"
        VideoFiles --> FaceAlign["Face Alignment<br/>ImageProcessor"]
        AudioFiles --> MelSpectro["Mel Spectrogram<br/>melspectrogram()"]
        RawDatasets --> QualityFilter["Quality Filtering<br/>SyncNet + Visual Quality"]
    end
    
    subgraph "Training Data Flow"
        FaceAlign --> UNetDataset["UNetDataset<br/>__getitem__()"]
        MelSpectro --> UNetDataset
        QualityFilter --> SyncNetDataset["SyncNetDataset<br/>__getitem__()"]
        UNetDataset --> TrainingSamples["Training Samples<br/>(pixel_values, masks, mel)"]
        SyncNetDataset --> SyncSamples["Sync Samples<br/>(frames, audio_samples, y)"]
    end
    
    subgraph "Inference Data Flow"
        VideoFiles --> LipsyncPipeline["LipsyncPipeline<br/>__call__()"]
        AudioFiles --> LipsyncPipeline
        LipsyncPipeline --> SyncedVideo["Lip-Synced Video<br/>(.mp4)"]
    end
    
    subgraph "Model Components"
        TrainingSamples --> UNet3D["UNet3DConditionModel"]
        SyncSamples --> SyncNet["StableSyncNet"]
        UNet3D --> Checkpoints["Model Checkpoints<br/>(.pt files)"]
        SyncNet --> Checkpoints
        Checkpoints --> LipsyncPipeline
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:43-115](), [latentsync/data/unet_dataset.py:29-57](), [latentsync/data/syncnet_dataset.py:29-51]()

## Inference Pipeline Data Flow

The inference pipeline processes input video and audio files through multiple stages to generate lip-synced output.

```mermaid
graph TB
    subgraph "Input Processing"
        VideoPath["video_path<br/>(str)"]
        AudioPath["audio_path<br/>(str)"]
        VideoPath --> ReadVideo["read_video()<br/>utils.util"]
        AudioPath --> ReadAudio["read_audio()<br/>utils.util"]
        ReadVideo --> VideoFrames["video_frames<br/>(np.ndarray)"]
        ReadAudio --> AudioSamples["audio_samples<br/>(torch.Tensor)"]
    end
    
    subgraph "Audio Feature Extraction"
        AudioPath --> Audio2Feat["audio_encoder.audio2feat()<br/>Audio2Feature"]
        Audio2Feat --> WhisperFeature["whisper_feature<br/>(numpy.ndarray)"]
        WhisperFeature --> Feature2Chunks["audio_encoder.feature2chunks()<br/>fps alignment"]
        Feature2Chunks --> WhisperChunks["whisper_chunks<br/>(list[torch.Tensor])"]
    end
    
    subgraph "Video Processing"
        VideoFrames --> LoopVideo["loop_video()<br/>handle audio/video length"]
        LoopVideo --> AffineTransform["affine_transform_video()<br/>face alignment"]
        AffineTransform --> ProcessedFaces["faces, boxes, affine_matrices<br/>(torch.Tensor, list, list)"]
    end
    
    subgraph "Diffusion Process"
        ProcessedFaces --> PrepareMasks["prepare_masks_and_masked_images()<br/>ImageProcessor"]
        PrepareMasks --> MaskLatents["mask_latents, masked_image_latents<br/>(torch.Tensor)"]
        WhisperChunks --> AudioEmbeds["audio_embeds<br/>(torch.Tensor)"]
        MaskLatents --> UNetInput["unet_input<br/>(concatenated latents)"]
        AudioEmbeds --> UNetForward["unet(unet_input, t, encoder_hidden_states)<br/>UNet3DConditionModel"]
        UNetInput --> UNetForward
        UNetForward --> NoisePred["noise_pred<br/>(torch.Tensor)"]
        NoisePred --> SchedulerStep["scheduler.step()<br/>DDIM denoising"]
        SchedulerStep --> Latents["latents<br/>(torch.Tensor)"]
    end
    
    subgraph "Output Generation"
        Latents --> DecodeLatents["decode_latents()<br/>VAE decode"]
        DecodeLatents --> DecodedLatents["decoded_latents<br/>(torch.Tensor)"]
        DecodedLatents --> PastePixels["paste_surrounding_pixels_back()<br/>mouth region only"]
        PastePixels --> RestoreVideo["restore_video()<br/>face restoration"]
        RestoreVideo --> SyncedFrames["synced_video_frames<br/>(np.ndarray)"]
        SyncedFrames --> WriteVideo["write_video() + ffmpeg<br/>final output"]
        WriteVideo --> OutputPath["video_out_path<br/>(.mp4)"]
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:313-478](), [latentsync/pipelines/lipsync_pipeline.py:364-370](), [latentsync/pipelines/lipsync_pipeline.py:281-310](), [latentsync/pipelines/lipsync_pipeline.py:424-458]()

## Training Data Flow

The training pipeline loads and processes video data for both UNet and SyncNet training, with different data preparation strategies.

```mermaid
graph TB
    subgraph "UNet Training Data Flow"
        UNetVideoPath["video_paths<br/>(list[str])"]
        UNetVideoPath --> VideoReader1["VideoReader<br/>(decord)"]
        VideoReader1 --> GetFrames1["get_frames()<br/>random sampling"]
        GetFrames1 --> GTFrames["gt_frames, ref_frames<br/>(np.ndarray)"]
        
        UNetVideoPath --> AudioReader1["AudioReader<br/>(decord)"]
        AudioReader1 --> ReadAudio1["read_audio()<br/>melspectrogram"]
        ReadAudio1 --> MelCache["mel cache<br/>(.pt files)"]
        MelCache --> CropAudio1["crop_audio_window()<br/>temporal alignment"]
        CropAudio1 --> MelWindow["mel<br/>(torch.Tensor)"]
        
        GTFrames --> PrepMasks["prepare_masks_and_masked_images()<br/>ImageProcessor"]
        PrepMasks --> TrainSample["UNet training sample<br/>(gt_pixel_values, masks, mel)"]
    end
    
    subgraph "SyncNet Training Data Flow"
        SyncVideoPath["video_paths<br/>(list[str])"]
        SyncVideoPath --> VideoReader2["VideoReader<br/>(decord)"]
        VideoReader2 --> GetFrames2["get_frames()<br/>sync + wrong pairs"]
        GetFrames2 --> SyncFrames["frames, wrong_frames<br/>(np.ndarray)"]
        
        SyncVideoPath --> AudioReader2["AudioReader<br/>(decord)"]
        AudioReader2 --> ReadAudio2["read_audio()<br/>melspectrogram"]
        ReadAudio2 --> CropAudio2["crop_audio_window()<br/>temporal alignment"]
        CropAudio2 --> SyncMel["mel<br/>(torch.Tensor)"]
        
        SyncFrames --> RandomChoice["random.choice()<br/>positive/negative"]
        RandomChoice --> ProcessImages["process_images()<br/>ImageProcessor"]
        ProcessImages --> SyncSample["SyncNet training sample<br/>(frames, audio_samples, y)"]
    end
    
    subgraph "Data Caching"
        MelCache --> CacheDir["audio_mel_cache_dir<br/>(filesystem)"]
        CacheDir --> CacheLoad["torch.load()<br/>cached mel spectrograms"]
    end
```

**Sources:** [latentsync/data/unet_dataset.py:90-152](), [latentsync/data/syncnet_dataset.py:84-139](), [latentsync/data/unet_dataset.py:59-67](), [latentsync/data/syncnet_dataset.py:53-61]()

## Data Format Transformations

The following table shows key data transformations that occur throughout the system:

| Stage | Input Format | Output Format | Transformation | Code Reference |
|-------|-------------|---------------|----------------|----------------|
| Video Input | `.mp4` files | `np.ndarray` (H,W,C) | `read_video()` | [latentsync/utils/util.py]() |
| Audio Input | `.wav` files | `torch.Tensor` (samples) | `read_audio()` | [latentsync/utils/util.py]() |
| Audio Features | Raw audio | `numpy.ndarray` (features) | `audio2feat()` | [latentsync/whisper/audio2feature.py]() |
| Audio Chunks | Audio features | `list[torch.Tensor]` | `feature2chunks()` | [latentsync/whisper/audio2feature.py]() |
| Face Alignment | Video frames | `torch.Tensor` (256x256) | `affine_transform()` | [latentsync/utils/image_processor.py]() |
| Mel Spectrogram | Audio samples | `torch.Tensor` (80, T) | `melspectrogram()` | [latentsync/utils/audio.py]() |
| VAE Encoding | RGB images | Latent tensors | `vae.encode()` | [latentsync/pipelines/lipsync_pipeline.py:224-226]() |
| VAE Decoding | Latent tensors | RGB images | `vae.decode()` | [latentsync/pipelines/lipsync_pipeline.py:140-144]() |
| Mask Preparation | Face images | Binary masks | `prepare_masks_and_masked_images()` | [latentsync/utils/image_processor.py]() |

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:140-144](), [latentsync/pipelines/lipsync_pipeline.py:222-229](), [latentsync/data/unet_dataset.py:59-67](), [latentsync/data/syncnet_dataset.py:53-61]()

## Processing Batch Sizes and Memory Management

The system handles data in specific batch configurations to optimize memory usage and processing efficiency.

```mermaid
graph LR
    subgraph "Inference Batching"
        NumFrames["num_frames<br/>(default: 16)"]
        WhisperChunks["whisper_chunks<br/>(variable length)"]
        NumFrames --> BatchCalc["math.ceil(len(chunks)/num_frames)<br/>num_inferences"]
        WhisperChunks --> BatchCalc
        BatchCalc --> InferenceBatches["inference batches<br/>(16-frame chunks)"]
    end
    
    subgraph "Training Batching"
        ConfigFrames["config.data.num_frames<br/>(configurable)"]
        ConfigFrames --> TrainBatch["training batch<br/>(num_frames per sample)"]
        TrainBatch --> DataLoader["DataLoader<br/>(batch_size from config)"]
    end
    
    subgraph "Memory Optimization"
        VAESlicing["enable_vae_slicing()<br/>reduce memory usage"]
        VRSeek["vr.seek(0)<br/>prevent memory leaks"]
        TempDir["temp_dir<br/>intermediate file storage"]
    end
```

**Sources:** [latentsync/pipelines/lipsync_pipeline.py:387-388](), [latentsync/pipelines/lipsync_pipeline.py:121-125](), [latentsync/data/unet_dataset.py:134](), [latentsync/data/syncnet_dataset.py:129]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt
- setup_env.sh

</details>



This page provides comprehensive instructions for installing and configuring the LatentSync environment. LatentSync is an end-to-end lip-sync method based on audio-conditioned latent diffusion models. This guide covers the required dependencies, environment setup, and checkpoint configurations needed to run both inference and training workflows.

For information about using the system after installation, see [Inference](#6), and for training your own models, see [Training](#5).

## System Requirements

Before installing LatentSync, ensure your system meets the following requirements:

### Hardware Requirements

| Component | Minimum Requirement | Recommended Specification |
|-----------|---------------------|---------------------------|
| GPU | NVIDIA GPU with 8GB VRAM | NVIDIA GPU with 20GB+ VRAM (for training) |
| RAM | 16GB | 32GB |
| Storage | 10GB free space | 100GB+ free space (for datasets) |
| CPU | 4+ cores | 8+ cores |

### Software Prerequisites

| Software | Version | Purpose |
|----------|---------|---------|
| CUDA | 12.1 | GPU acceleration |
| Python | 3.10.13 | Runtime environment |
| ffmpeg | Latest | Video processing |

Sources: [README.md:85-103](), [requirements.txt]()

## Installation Process Overview

**Setup Script Execution Flow**

```mermaid
flowchart TD
    start["setup_env.sh"] --> conda_env["conda create -y -n latentsync python=3.10.13"]
    conda_env --> activate["conda activate latentsync"]
    activate --> ffmpeg_install["conda install -y -c conda-forge ffmpeg"]
    ffmpeg_install --> pip_install["pip install -r requirements.txt"]
    pip_install --> opencv_deps["sudo apt -y install libgl1"]
    opencv_deps --> hf_download1["huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt"]
    hf_download1 --> hf_download2["huggingface-cli download ByteDance/LatentSync-1.6 latentsync_unet.pt"]
    
    subgraph "File System Setup"
        hf_download2 --> checkpoints_dir["./checkpoints/"]
        checkpoints_dir --> whisper_dir["./checkpoints/whisper/"]
        whisper_dir --> model_files["latentsync_unet.pt, whisper/tiny.pt"]
    end
    
    subgraph "Verification Targets"
        model_files --> gradio_app["gradio_app.py"]
        model_files --> inference_sh["inference.sh"]
        model_files --> LipsyncPipeline["LipsyncPipeline class"]
    end
```

**Critical Installation Components**

| Setup Stage | File/Command | Code Entity | Purpose |
|-------------|--------------|-------------|---------|
| Environment | `conda create -n latentsync` | Python 3.10.13 | Runtime environment |
| Dependencies | `pip install -r requirements.txt` | All package imports | Package installation |
| Models | `huggingface-cli download` | `checkpoints/latentsync_unet.pt` | UNet3D weights |
| Models | `huggingface-cli download` | `checkpoints/whisper/tiny.pt` | Audio encoder weights |

Sources: [setup_env.sh:1-18]()

## Setting Up the Environment

LatentSync provides two methods for environment setup: an automated script for convenience or manual installation for more control.

### Method 1: Using the Setup Script (Recommended)

The repository includes a setup script that automates the entire installation process:

1. Clone the repository (if you haven't already):
   ```bash
   git clone https://github.com/bytedance/LatentSync.git
   cd LatentSync
   ```

2. Run the setup script:
   ```bash
   source setup_env.sh
   ```

This script will:
- Create a new conda environment named `latentsync` with Python 3.10.13
- Install ffmpeg via conda
- Install all required Python dependencies from `requirements.txt`
- Install system dependencies for OpenCV
- Download the required model checkpoints from HuggingFace

Sources: [setup_env.sh:1-18](), [README.md:87-91]()

### Method 2: Manual Installation

If you prefer to install components manually or encounter issues with the setup script:

1. Create and activate a conda environment:
   ```bash
   conda create -y -n latentsync python=3.10.13
   conda activate latentsync
   ```

2. Install ffmpeg:
   ```bash
   conda install -y -c conda-forge ffmpeg
   ```

3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Install OpenCV system dependencies (if on Ubuntu/Debian):
   ```bash
   sudo apt -y install libgl1
   ```

Sources: [setup_env.sh:3-14](), [requirements.txt:1-25]()

## Python Dependencies

**Dependency Installation Flow with Code Entities**

```mermaid
graph TD
    subgraph "Core ML Framework"
        torch["torch==2.5.1"] --> UNet3DConditionModel["UNet3DConditionModel"]
        torchvision["torchvision==0.20.1"] --> image_transforms["Image Transforms"]
        diffusers["diffusers==0.32.2"] --> DDIMScheduler["DDIMScheduler"]
        diffusers --> AutoencoderKL["AutoencoderKL"]
        transformers["transformers==4.48.0"] --> WhisperModel["WhisperModel"]
    end
    
    subgraph "Video Processing Pipeline"
        decord["decord==0.6.0"] --> video_loading["Video Loading in preprocess/"]
        opencv_python["opencv-python==4.9.0.80"] --> face_alignment["Face Alignment Utils"]
        ffmpeg_python["ffmpeg-python==0.2.0"] --> video_conversion["Video Format Conversion"]
        scenedetect["scenedetect==0.6.1"] --> scene_segmentation["Scene Segmentation"]
    end
    
    subgraph "Audio Processing"
        librosa["librosa==0.10.1"] --> audio_features["Audio Feature Extraction"]
        python_speech_features["python_speech_features==0.6"] --> Audio2Feature["Audio2Feature Class"]
        transformers --> whisper_encoder["Whisper Audio Encoder"]
    end
    
    subgraph "Face Processing Stack"
        face_alignment["face-alignment==1.4.1"] --> landmark_detection["Landmark Detection"]
        mediapipe["mediapipe==0.10.11"] --> face_detection["Face Detection"]
        insightface["insightface==0.7.3"] --> face_recognition["Face Recognition Models"]
        onnxruntime_gpu["onnxruntime-gpu==1.21.0"] --> onnx_inference["ONNX Model Inference"]
    end
    
    subgraph "User Interfaces"
        gradio["gradio==5.24.0"] --> gradio_app["gradio_app.py"]
        huggingface_hub["huggingface-hub==0.30.2"] --> model_download["Model Checkpoint Download"]
    end
    
    subgraph "Training & Optimization"
        accelerate["accelerate==0.26.1"] --> distributed_training["Distributed Training"]
        lpips["lpips==0.1.4"] --> perceptual_loss["Perceptual Loss Computation"]
        kornia["kornia==0.8.0"] --> image_augmentation["Image Augmentation"]
        DeepCache["DeepCache==0.1.1"] --> inference_speedup["Inference Speedup"]
    end
```

**Key Dependencies and Their Code Integration**

| Package | Version | Primary Code Integration | Purpose |
|---------|---------|--------------------------|---------|
| `torch` | 2.5.1 | `UNet3DConditionModel`, `AutoencoderKL` | Core PyTorch models |
| `diffusers` | 0.32.2 | `DDIMScheduler`, `LipsyncPipeline` | Diffusion framework |
| `transformers` | 4.48.0 | `WhisperModel`, `Audio2Feature` | Audio processing |
| `decord` | 0.6.0 | Video loading in `preprocess/` | Fast video decoding |
| `opencv-python` | 4.9.0.80 | Face alignment utilities | Computer vision |
| `gradio` | 5.24.0 | `gradio_app.py` | Web interface |
| `insightface` | 0.7.3 | Face recognition models | Face processing |
| `accelerate` | 0.26.1 | Training scripts | Distributed training |

Sources: [requirements.txt:1-26]()

## Downloading Model Checkpoints

LatentSync requires pre-trained model checkpoints to function. The setup script automatically downloads these, but you can also download them manually.

### Automatic Download (via setup script)

The `setup_env.sh` script downloads the required checkpoints automatically:
```bash
huggingface-cli download ByteDance/LatentSync-1.6 whisper/tiny.pt --local-dir checkpoints
huggingface-cli download ByteDance/LatentSync-1.6 latentsync_unet.pt --local-dir checkpoints
```

### Manual Download

You can manually download the checkpoints from the HuggingFace repository:

1. Visit the [ByteDance/LatentSync-1.6](https://huggingface.co/ByteDance/LatentSync-1.6) repository
2. Download `latentsync_unet.pt` and `whisper/tiny.pt`
3. Place them in the `checkpoints` directory with the following structure:
   ```
   ./checkpoints/
   |-- latentsync_unet.pt
   |-- whisper
   |   `-- tiny.pt
   ```

For training, you may also need the SyncNet checkpoint:
```bash
huggingface-cli download ByteDance/LatentSync-1.6 stable_syncnet.pt --local-dir checkpoints
```

Sources: [setup_env.sh:17-18]()

## Directory Structure After Setup

**Post-Installation Directory Layout with Code Entities**

```
LatentSync/
├── checkpoints/                    # Model weights directory
│   ├── latentsync_unet.pt          # UNet3DConditionModel weights
│   ├── stable_syncnet.pt           # StableSyncNet weights (optional)
│   └── whisper/
│       └── tiny.pt                 # WhisperModel weights
├── configs/                        # YAML configuration files
│   └── unet/                       # UNet training configs
│       ├── stage1.yaml             # Stage 1 training config
│       ├── stage2.yaml             # Stage 2 training config
│       └── stage2_efficient.yaml   # Memory-efficient config
├── latentsync/                     # Core source code
│   ├── models/                     # Model implementations
│   │   ├── unet.py                 # UNet3DConditionModel
│   │   └── syncnet.py              # StableSyncNet
│   ├── pipelines/                  # Inference pipelines
│   │   └── lipsync.py              # LipsyncPipeline
│   └── utils/                      # Utility functions
├── preprocess/                     # Data preprocessing
├── scripts/                        # Training and inference scripts
│   ├── train_unet.py               # UNet training script
│   └── inference.py                # Inference script
├── requirements.txt                # Python dependencies
├── setup_env.sh                    # Automated setup script
├── inference.sh                    # CLI inference wrapper
└── gradio_app.py                   # Gradio web interface
```

**Key Code Entity Locations**

| Directory | Primary Classes/Functions | Purpose |
|-----------|---------------------------|---------|
| `latentsync/models/` | `UNet3DConditionModel`, `StableSyncNet` | Model definitions |
| `latentsync/pipelines/` | `LipsyncPipeline` | Inference pipeline |
| `scripts/` | `train_unet.py`, `inference.py` | Main execution scripts |
| `checkpoints/` | Model weights files | Pre-trained parameters |
| `configs/unet/` | YAML configuration files | Training hyperparameters |

Sources: [setup_env.sh:17-18]()

## Verifying Installation

To verify that your installation was successful, you can run a simple inference test:

### Option 1: Using the Gradio Web Interface

```bash
python gradio_app.py
```

This should start a web server without errors and open a browser window with the LatentSync interface.

### Option 2: Using the Command Line

```bash
./inference.sh
```

This script runs the inference pipeline on a sample video.

If either of these commands runs without errors, your installation is working correctly.

Sources: [README.md:108-122]()

## Hardware-Specific Configurations

LatentSync has different resource requirements depending on your use case:

| Operation | VRAM Requirement | Configuration |
|-----------|------------------|---------------|
| Inference | 7.8 GB | Default |
| Training (Stage 1) | 23 GB | configs/unet/stage1.yaml |
| Training (Stage 2) | 30 GB | configs/unet/stage2.yaml |
| Training (Stage 2 Efficient) | 20 GB | configs/unet/stage2_efficient.yaml |

For users with consumer-grade GPUs like RTX 3090 (24GB VRAM), the efficient training configuration is recommended.

Sources: [README.md:106](), [README.md:164-168]()

## Troubleshooting Common Issues

### CUDA Version Mismatch

**Symptom**: Error messages about CUDA version incompatibility  
**Solution**: Ensure you have CUDA 12.1 installed, or modify the PyTorch installation in [requirements.txt:1-3]() to match your CUDA version.

### Missing System Libraries

**Symptom**: `ImportError` when importing OpenCV  
**Solution**: Install missing system libraries:
```bash
sudo apt install libgl1-mesa-glx
```

### Checkpoint Download Issues

**Symptom**: "Unable to download model" errors  
**Solution**: 
- Ensure you have a stable internet connection
- Install or update huggingface-cli: `pip install -U huggingface_hub`
- Try manual download from the HuggingFace website

### Out of Memory Errors During Training

**Symptom**: CUDA out of memory errors when training  
**Solution**: 
- Use the efficient configuration: `configs/unet/stage2_efficient.yaml`
- Reduce batch size in the configuration file
- Use gradient accumulation by increasing `gradient_accumulation_steps`

Sources: [README.md:164-168](), [requirements.txt:1-3]()

## Next Steps

After successful installation, you can:

1. Run inference on your videos - see [Inference](#6)
2. Process your own dataset for training - see [Data Preprocessing Pipeline](#4)
3. Train your own models - see [Training](#5)

Sources: [README.md:104-198]()

---

# Page: Data Preprocessing Pipeline

# Data Preprocessing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data_processing_pipeline.sh
- preprocess/affine_transform.py
- preprocess/filter_visual_quality.py
- preprocess/sync_av.py

</details>



## Introduction

The Data Preprocessing Pipeline is a critical component of the LatentSync system, responsible for preparing high-quality training data for lip-synchronization models. This document explains the comprehensive process for transforming raw video datasets into well-synchronized, high-resolution, and visually appealing training samples.

For information about how the processed data is used in training, see [Training](#5).

## Pipeline Overview

The preprocessing pipeline consists of sequential filtering and transformation steps that prepare raw video data for training. Each step is implemented as a multi-GPU processing module:

**Core Processing Pipeline**
```mermaid
flowchart TD
    RawVideos["Raw Video Dataset"] --> FilterHighRes["filter_high_resolution.py"]
    FilterHighRes --> DetectShot["detect_shot.py"]
    DetectShot --> AffineTransform["affine_transform_multi_gpus()"]
    AffineTransform --> SyncAV["sync_av_multi_gpus()"]
    SyncAV --> FilterQuality["filter_visual_quality_multi_gpus()"]
    FilterQuality --> HighQualityVideos["high_visual_quality/"]
    
    subgraph "Face Processing"
        VideoProcessor["VideoProcessor.affine_transform_video()"]
        InsightFace["InsightFace Landmarks"]
    end
    
    subgraph "Sync Evaluation"
        SyncNetEval["SyncNetEval"]
        SyncNetDetector["SyncNetDetector"]
        syncnet_eval["syncnet_eval()"]
    end
    
    subgraph "Quality Assessment"
        HyperNet["HyperNet"]
        TargetNet["TargetNet"]
        HyperIQA["HyperIQA Score >= 40"]
    end
    
    AffineTransform --> VideoProcessor
    VideoProcessor --> InsightFace
    
    SyncAV --> SyncNetEval
    SyncAV --> SyncNetDetector
    SyncAV --> syncnet_eval
    
    FilterQuality --> HyperNet
    FilterQuality --> TargetNet
    FilterQuality --> HyperIQA
```

Sources: [preprocess/affine_transform.py:79-104](), [preprocess/sync_av.py:80-104](), [preprocess/filter_visual_quality.py:105-121]()

## Implementation Components

The pipeline is implemented through several Python modules that handle specific preprocessing tasks. Each module supports multi-GPU processing for efficiency:

**Module Architecture**
```mermaid
flowchart TD
    MainPipeline["data_processing_pipeline.sh"] --> AffineModule["preprocess/affine_transform.py"]
    MainPipeline --> SyncModule["preprocess/sync_av.py"]
    MainPipeline --> QualityModule["preprocess/filter_visual_quality.py"]
    
    AffineModule --> affine_transform_multi_gpus["affine_transform_multi_gpus()"]
    affine_transform_multi_gpus --> VideoProcessor["VideoProcessor"]
    affine_transform_multi_gpus --> combine_video_audio["combine_video_audio()"]
    
    SyncModule --> sync_av_multi_gpus["sync_av_multi_gpus()"]
    sync_av_multi_gpus --> SyncNetEval["SyncNetEval"]
    sync_av_multi_gpus --> SyncNetDetector["SyncNetDetector"]
    sync_av_multi_gpus --> adjust_offset["adjust_offset()"]
    
    QualityModule --> filter_visual_quality_multi_gpus["filter_visual_quality_multi_gpus()"]
    filter_visual_quality_multi_gpus --> HyperNet["HyperNet"]
    filter_visual_quality_multi_gpus --> TargetNet["TargetNet"]
    
    subgraph "Multi-GPU Pattern"
        gather_paths["gather_paths()"]
        split_function["split()"]
        ProcessPool["Process Pool"]
    end
    
    affine_transform_multi_gpus --> gather_paths
    sync_av_multi_gpus --> gather_paths
    filter_visual_quality_multi_gpus --> gather_paths
    
    gather_paths --> split_function
    split_function --> ProcessPool
```

Sources: [preprocess/affine_transform.py:26-36](), [preprocess/sync_av.py:28-39](), [preprocess/filter_visual_quality.py:30-41]()

## Processing Steps

### 1. Filtering High Resolution Videos

This step ensures that faces in videos are of sufficient resolution for training.

**Process:**
1. MediaPipe face detection is applied to sample frames from each video
2. Face bounding box dimensions are measured
3. Videos with face dimensions smaller than the specified resolution (default 256×256) are discarded

**Technical Implementation:**
- The `FaceDetector` class uses MediaPipe's `face_detection` module with a minimum detection confidence of 0.5
- Sample frames (first, middle, and last) are extracted from each video
- Videos are kept only if all sampled frames contain faces of sufficient size

Sources: [preprocess/filter_high_resolution.py:37-70]()

### 2. Scene Detection and Segmentation

This step divides videos into coherent segments based on scene changes.

**Process:**
1. PySceneDetect's content-based detection identifies scene boundaries
2. Videos are split at detected scene changes
3. Each segment is saved as a separate video file

**Technical Implementation:**
- The `detect_shot` function uses PySceneDetect with adaptive detection and a threshold of 2
- Output segments are named using the pattern `{original_name}_shot_{scene_number}`
- This ensures each segment contains a single continuous scene, which is important for training consistency

Sources: [preprocess/detect_shot.py:35-40]()

### 3. Face Alignment and Transformation

The `affine_transform.py` module standardizes face position and orientation using the `VideoProcessor` class from the image processing subsystem.

**Process:**
1. The `VideoProcessor.affine_transform_video()` method detects facial landmarks
2. An affine transformation matrix is computed to align faces to a standard position
3. The transformation is applied to all video frames
4. Audio is preserved and recombined using the `combine_video_audio()` function

**Technical Implementation:**
- The `affine_transform_multi_gpus()` function orchestrates multi-GPU processing
- The `func()` worker function processes video batches on individual GPUs
- FFmpeg is used for audio extraction and video reassembly
- Temporary files are managed in process-specific directories

**Face Alignment Processing Flow**
```mermaid
flowchart TD
    gather_video_paths["gather_video_paths()"] --> split_paths["split()"]
    split_paths --> MultiGPU["Multi-GPU Process Pool"]
    
    subgraph "Worker Process (func)"
        VideoProcessor["VideoProcessor(resolution, device)"]
        VideoProcessor --> affine_transform_video["affine_transform_video()"]
        affine_transform_video --> video_frames["Transformed Frames"]
        video_frames --> combine_video_audio["combine_video_audio()"]
        
        subgraph "Audio Processing"
            ffmpeg_extract["ffmpeg audio extraction"]
            ffmpeg_merge["ffmpeg video + audio merge"]
        end
        
        combine_video_audio --> ffmpeg_extract
        combine_video_audio --> ffmpeg_merge
    end
    
    MultiGPU --> VideoProcessor
```

Sources: [preprocess/affine_transform.py:56-71](), [preprocess/affine_transform.py:38-54](), [preprocess/affine_transform.py:79-104]()

### 4. Audio-Visual Synchronization

The `sync_av.py` module evaluates and corrects audio-visual synchronization using SyncNet models.

**Process:**
1. `SyncNetEval` evaluates synchronization between audio and visual speech
2. `SyncNetDetector` performs face detection for sync evaluation
3. `syncnet_eval()` computes AV offset and confidence score
4. Videos with confidence below threshold (default 3) or offset > 6 frames are discarded
5. `adjust_offset()` corrects timing using FFmpeg for acceptable videos

**Technical Implementation:**
- The `sync_av_multi_gpus()` function manages multi-GPU processing
- SyncNet model is loaded from `checkpoints/auxiliary/syncnet_v2.model`
- Temporary directories store detection results and evaluation outputs
- FFmpeg performs audio track offset adjustment with frame-accurate timing

**Synchronization Processing Flow**
```mermaid
flowchart TD
    func["func(sync_conf_threshold, paths, device_id)"] --> LoadModels["Load SyncNet Models"]
    LoadModels --> SyncNetEval["SyncNetEval(device)"]
    LoadModels --> SyncNetDetector["SyncNetDetector(device)"]
    
    SyncNetEval --> syncnet_eval["syncnet_eval()"]
    SyncNetDetector --> syncnet_eval
    
    syncnet_eval --> av_offset["av_offset"]
    syncnet_eval --> conf["confidence"]
    
    av_offset --> ThresholdCheck{"conf >= threshold &\nabs(offset) <= 6"}
    conf --> ThresholdCheck
    
    ThresholdCheck -->|Pass| OffsetCheck{"offset == 0?"}
    ThresholdCheck -->|Fail| Discard["Discard Video"]
    
    OffsetCheck -->|Yes| shutil_copy["shutil.copy()"]
    OffsetCheck -->|No| adjust_offset["adjust_offset()"]
    
    adjust_offset --> ffmpeg["ffmpeg -itsoffset"]
    shutil_copy --> OutputVideo["Synced Video"]
    ffmpeg --> OutputVideo
```

Sources: [preprocess/sync_av.py:47-72](), [preprocess/sync_av.py:42-44](), [preprocess/sync_av.py:80-104]()

### 5. Visual Quality Assessment

The `filter_visual_quality.py` module filters videos based on perceptual quality using HyperIQA models.

**Process:**
1. `read_video()` extracts sample frames (first, middle, last) from each video
2. `HyperNet` generates network parameters for quality assessment
3. `TargetNet` produces quality scores (0-100 scale, higher is better)
4. Videos with scores below threshold (default 40) are kept for training
5. `shutil.copy()` preserves high-quality videos to the output directory

**Technical Implementation:**
- The `filter_visual_quality_multi_gpus()` function manages multi-GPU processing
- HyperIQA model is loaded from `checkpoints/auxiliary/koniq_pretrained.pkl`
- Sample frames undergo torchvision transforms (CenterCrop, Normalize)
- Quality prediction uses the mean score across sample frames

**Quality Assessment Processing Flow**
```mermaid
flowchart TD
    func["func(paths, device_id)"] --> LoadModel["Load HyperNet Model"]
    LoadModel --> koniq_pretrained["koniq_pretrained.pkl"]
    
    func --> ProcessVideo["Process Video"]
    ProcessVideo --> read_video["read_video()"]
    read_video --> SampleFrames["Sample Frames:\nfirst, middle, last"]
    
    SampleFrames --> torchvision_transforms["torchvision.transforms"]
    torchvision_transforms --> CenterCrop["CenterCrop(224)"]
    torchvision_transforms --> Normalize["Normalize(ImageNet)"]
    
    Normalize --> HyperNet["HyperNet(frames)"]
    HyperNet --> paras["Network Parameters"]
    
    paras --> TargetNet["TargetNet(paras)"]
    TargetNet --> target_in_vec["paras['target_in_vec']"]
    target_in_vec --> pred["Quality Prediction"]
    
    pred --> mean_score["pred.mean().item()"]
    mean_score --> QualityThreshold{"score >= 40?"}
    
    QualityThreshold -->|Yes| shutil_copy["shutil.copy()"]
    QualityThreshold -->|No| Discard["Discard Video"]
    
    shutil_copy --> HighQualityOutput["high_visual_quality/"]
```

Sources: [preprocess/filter_visual_quality.py:56-97](), [preprocess/filter_visual_quality.py:44-53](), [preprocess/filter_visual_quality.py:59-72]()

## Pipeline Configuration

The pipeline can be configured through the `data_processing_pipeline.sh` script with the following parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `total_num_workers` | Total number of worker processes | 96 |
| `per_gpu_num_workers` | Number of processes per GPU | 12 |
| `resolution` | Target resolution for face detection and alignment | 256 |
| `sync_conf_threshold` | Minimum sync confidence score | 3 |
| `temp_dir` | Directory for temporary files | temp |
| `input_dir` | Directory containing raw input videos | (required) |

Example configuration:

```bash
python -m preprocess.data_processing_pipeline \
    --total_num_workers 96 \
    --per_gpu_num_workers 12 \
    --resolution 256 \
    --sync_conf_threshold 3 \
    --temp_dir temp \
    --input_dir /path/to/your/raw/videos
```

Sources: [data_processing_pipeline.sh:1-9]()

## Multi-GPU Processing Pattern

All preprocessing modules follow a consistent multi-GPU processing pattern for efficient large-scale video processing:

**Common Multi-GPU Architecture:**

| Component | Function | Purpose |
|-----------|----------|---------|
| `gather_paths()` | Path collection | Recursively collect all video file paths |
| `split()` | Workload distribution | Divide paths across GPU workers |
| `Process` | Worker processes | Individual GPU processing instances |
| `torch.cuda.device_count()` | GPU detection | Determine available GPU resources |

**Multi-GPU Processing Implementation**
```mermaid
flowchart TD
    InputDir["Input Directory"] --> gather_paths["gather_paths()"]
    gather_paths --> GlobalPaths["Global paths[] list"]
    
    GlobalPaths --> torch_cuda_device_count["torch.cuda.device_count()"]
    torch_cuda_device_count --> num_devices["num_devices"]
    
    GlobalPaths --> split_function["split(paths, num_workers * num_devices)"]
    split_function --> SplitPaths["Split Path Lists"]
    
    SplitPaths --> ProcessCreation["Process Creation Loop"]
    
    subgraph "Process Creation"
        ProcessCreation --> GPULoop["for i in range(num_devices)"]
        GPULoop --> WorkerLoop["for j in range(num_workers)"]
        WorkerLoop --> ProcessStart["Process(target=func, args=(paths, device_id))"]
        ProcessStart --> ProcessList["processes.append(process)"]
    end
    
    ProcessList --> ProcessJoin["process.join() for all processes"]
    ProcessJoin --> Complete["Processing Complete"]
    
    subgraph "Worker Function Pattern"
        WorkerFunc["func(paths, device_id)"]
        WorkerFunc --> DeviceSetup["device = f'cuda:{device_id}'"]
        WorkerFunc --> ModelLoad["Load Models on GPU"]
        WorkerFunc --> VideoLoop["for video_input, video_output in paths"]
    end
    
    ProcessStart --> WorkerFunc
```

**Implementation Example from `affine_transform.py`:**
- `affine_transform_multi_gpus()` orchestrates the multi-GPU processing
- `split()` function at [preprocess/affine_transform.py:74-76]() divides workload evenly
- Process creation loop at [preprocess/affine_transform.py:94-101]() spawns workers
- Each worker process operates on a specific GPU with dedicated path subset

Sources: [preprocess/affine_transform.py:79-104](), [preprocess/sync_av.py:80-104](), [preprocess/filter_visual_quality.py:105-121](), [preprocess/affine_transform.py:74-76]()

## Fault Tolerance

The pipeline is designed to be fault-tolerant:

1. Each step creates a new output directory, preserving intermediate results
2. If a process is interrupted, it can be resumed without redoing previous steps
3. Error handling is implemented in each processing function to skip problematic videos
4. The directory structure shows progression through the pipeline:
   - `high_resolution/` → `shot/` → `segmented/` → `affine_transformed/` → `av_synced/` → `high_visual_quality/`

Sources: [README.md:144-147]()

## Output Characteristics

After processing, videos in the final `high_visual_quality` directory have the following characteristics:

- Face resolution of at least 256×256 pixels
- Standard video frame rate of 25 FPS
- Audio sample rate of 16000 Hz
- Coherent segments of 5-10 seconds
- Standardized face position and orientation
- Audio-visual synchronization with confidence score ≥ 3
- Visual quality score ≥ 40 on the HyperIQA scale

These processed videos provide high-quality training data for the LatentSync models.

Sources: [README.md:129-140]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/changelog_v1.6.md
- scripts/train_unet.py
- train_unet.sh

</details>



This page provides a comprehensive overview of the training process for LatentSync models. It covers both the UNet and SyncNet training pipelines, including configuration options, loss functions, and execution procedures. For information about data preprocessing needed before training, see [Data Preprocessing Pipeline](#4). For details on using trained models for inference, see [Inference](#6).

## 1. Training Architecture Overview

LatentSync's training system consists of two primary training pipelines: UNet training and SyncNet training. The UNet is responsible for generating lip movements that match the audio input, while SyncNet measures audio-visual synchronization confidence.

### Training System Architecture

```mermaid
flowchart TD
    subgraph "Core Training Components"
        subgraph "UNet Training Pipeline"
            UNetDataset["UNetDataset"] --> TrainDataLoader["torch.utils.data.DataLoader"]
            TrainDataLoader --> UNet3DConditionModel["UNet3DConditionModel"]
            UNet3DConditionModel --> LossCalculation["Loss Calculation"]
            
            subgraph "Loss Components"
                MSELoss["F.mse_loss (reconstruction)"]
                LPIPSLoss["lpips.LPIPS (perceptual)"]
                CosineLoss["cosine_loss (sync)"]
                TREPALoss["TREPALoss (temporal)"]
            end
            
            MSELoss --> LossCalculation
            LPIPSLoss --> LossCalculation
            CosineLoss --> LossCalculation
            TREPALoss --> LossCalculation
            
            LossCalculation --> AdamWOptimizer["torch.optim.AdamW"]
            AdamWOptimizer --> CheckpointSaving["torch.save"]
        end
        
        subgraph "Audio Processing"
            Audio2Feature["Audio2Feature"] --> WhisperModel["Whisper Model"]
            WhisperModel --> AudioEmbeddings["Audio Embeddings"]
            AudioEmbeddings --> UNet3DConditionModel
        end
        
        subgraph "Visual Processing"
            AutoencoderKL["AutoencoderKL (VAE)"] --> LatentSpace["Latent Space"]
            LatentSpace --> UNet3DConditionModel
            DDIMScheduler["DDIMScheduler"] --> UNet3DConditionModel
        end
        
        subgraph "Sync Supervision"
            StableSyncNet["StableSyncNet"] --> CosineLoss
        end
        
        subgraph "Validation"
            LipsyncPipeline["LipsyncPipeline"] --> SyncNetEval["SyncNetEval"]
            SyncNetEval --> SyncNetDetector["SyncNetDetector"]
        end
    end
```

Sources: [scripts/train_unet.py:40-42](), [scripts/train_unet.py:126-131](), [scripts/train_unet.py:136-143](), [scripts/train_unet.py:214-221]()

## 2. UNet Training

The UNet model is the core component of LatentSync responsible for generating synchronized lip movements based on audio input. The training process uses a diffusion-based approach with multiple loss functions to ensure high-quality and accurate lip synchronization.

### 2.1 Configuration Options

LatentSync provides different UNet configuration files to accommodate various hardware capabilities and training stages:

| Configuration | File | Resolution | Description |
|---------------|------|------------|-------------|
| Stage 1 (512) | `configs/unet/stage1_512.yaml` | 512x512 | Initial training stage with higher resolution |
| Stage 2 (512) | `configs/unet/stage2_512.yaml` | 512x512 | Advanced training with full loss components |
| Stage 2 (256) | `configs/unet/stage2_256.yaml` | 256x256 | Lower resolution for reduced memory usage |

The configuration files control key training parameters through the `OmegaConf` framework, including model architecture, loss weights, and training hyperparameters.

Sources: [train_unet.sh:4](), [scripts/train_unet.py:516-517](), [docs/changelog_v1.6.md:3-6]()

### 2.2 UNet Training Process

The UNet training process follows a latent diffusion approach with multi-modal conditioning:

### UNet Training Data Flow

```mermaid
flowchart TD
    subgraph "Input Processing"
        BatchData["UNetDataset batch"] --> VideoFrames["gt_pixel_values, masked_pixel_values, ref_pixel_values"]
        BatchData --> AudioData["video_path, start_idx, mel"]
        BatchData --> MaskData["masks"]
        
        VideoFrames --> VAEEncode["vae.encode()"]
        AudioData --> AudioProcessing["audio_encoder.audio2feat()"]
        
        VAEEncode --> LatentRearrange["rearrange + scaling"]
        AudioProcessing --> AudioEmbeds["audio_embeds"]
        
        LatentRearrange --> LatentTensors["gt_latents, masked_latents, ref_latents"]
        MaskData --> MaskInterpolate["F.interpolate()"]
        MaskInterpolate --> MaskLatents["masks (latent resolution)"]
    end
    
    subgraph "Diffusion Process"
        LatentTensors --> NoiseGeneration["torch.randn_like()"]
        NoiseGeneration --> NoiseScheduler["noise_scheduler.add_noise()"]
        NoiseScheduler --> NoisyLatents["noisy_gt_latents"]
        
        NoisyLatents --> UNetInput["torch.cat([noisy_gt_latents, masks, masked_latents, ref_latents])"]
        UNetInput --> UNet3D["unet(unet_input, timesteps, encoder_hidden_states=audio_embeds)"]
        AudioEmbeds --> UNet3D
        
        UNet3D --> PredNoise["pred_noise"]
        PredNoise --> OneSampling["one_step_sampling()"]
        OneSampling --> PredLatents["pred_latents"]
    end
    
    subgraph "Loss Computation"
        PredNoise --> ReconLoss["F.mse_loss(pred_noise, target)"]
        PredLatents --> VAEDecode["vae.decode()"]
        VAEDecode --> PredPixels["pred_pixel_values"]
        
        PredPixels --> LPIPSLoss["lpips_loss_func()"]
        PredPixels --> TREPALoss["trepa_loss_func()"]
        PredPixels --> SyncNetLoss["syncnet(syncnet_input, mel)"]
        
        ReconLoss --> TotalLoss["Weighted Sum"]
        LPIPSLoss --> TotalLoss
        TREPALoss --> TotalLoss
        SyncNetLoss --> TotalLoss
    end
```

Sources: [scripts/train_unet.py:288-421](), [scripts/train_unet.py:264-286](), [scripts/train_unet.py:352-364]()

### 2.3 Loss Functions

The UNet training incorporates multiple loss functions to ensure high-quality lip synchronization:

| Loss Function | Implementation | Weight Parameter | Purpose |
|---------------|----------------|------------------|---------|
| **Reconstruction Loss** | `F.mse_loss(pred_noise.float(), target.float())` | `config.run.recon_loss_weight` | Pixel-level accuracy of noise prediction |
| **Perceptual Loss** | `lpips.LPIPS(net="vgg")` | `config.run.perceptual_loss_weight` | Visual quality and natural appearance |
| **Sync Loss** | `cosine_loss(vision_embeds, audio_embeds)` | `config.run.sync_loss_weight` | Audio-visual synchronization |
| **TREPA Loss** | `TREPALoss()` | `config.run.trepa_loss_weight` | Temporal consistency across frames |

### Loss Calculation Implementation

The total loss combines all components with configurable weights:

```python
loss = (
    recon_loss * config.run.recon_loss_weight
    + sync_loss * config.run.sync_loss_weight
    + lpips_loss * config.run.perceptual_loss_weight
    + trepa_loss * config.run.trepa_loss_weight
)
```

**Key Implementation Details:**
- Reconstruction loss operates on predicted vs. ground truth noise in latent space
- Perceptual loss uses LPIPS with VGG backbone on lower half of decoded frames
- Sync loss uses `StableSyncNet` to compare visual and audio embeddings via cosine similarity
- TREPA loss enforces temporal consistency between consecutive frames
- All losses support conditional computation based on weight configuration

Sources: [scripts/train_unet.py:359-421](), [scripts/train_unet.py:372-378](), [scripts/train_unet.py:381-390](), [scripts/train_unet.py:409-413]()

### 2.4 Training Implementation Details

The UNet training implementation includes several advanced techniques for scalability and stability:

### Training Optimizations

| Technique | Implementation | Configuration |
|-----------|----------------|---------------|
| **Distributed Training** | `DistributedDataParallel`, `init_dist()` | `torchrun --nnodes=1 --nproc_per_node=1` |
| **Mixed-Precision Training** | `torch.amp.GradScaler`, `torch.autocast` | `config.run.mixed_precision_training` |
| **Gradient Checkpointing** | `unet.enable_gradient_checkpointing()` | `config.run.enable_gradient_checkpointing` |
| **Gradient Clipping** | `torch.nn.utils.clip_grad_norm_` | `config.optimizer.max_grad_norm` |
| **Motion Module Training** | Selective parameter freezing | `config.run.trainable_modules` |

### Training Loop Components

```mermaid
flowchart TD
    subgraph "Training Loop Implementation"
        InitDist["init_dist()"] --> SetSeed["set_seed()"]
        SetSeed --> DatasetCreate["UNetDataset + DistributedSampler"]
        DatasetCreate --> DataLoader["torch.utils.data.DataLoader"]
        
        DataLoader --> BatchProcess["Batch Processing"]
        BatchProcess --> ForwardPass["Forward Pass (autocast)"]
        ForwardPass --> LossCalc["Loss Calculation"]
        LossCalc --> Backward["Backward Pass (scaler)"]
        Backward --> GradClip["Gradient Clipping"]
        GradClip --> OptimizerStep["optimizer.step()"]
        OptimizerStep --> LRStep["lr_scheduler.step()"]
        
        subgraph "Validation & Checkpointing"
            CheckpointSave["torch.save(state_dict)"]
            ValidationRun["pipeline() validation"]
            SyncEval["syncnet_eval() confidence"]
            PlotChart["plot_loss_chart()"]
        end
        
        LRStep --> CheckpointSave
        CheckpointSave --> ValidationRun
        ValidationRun --> SyncEval
        SyncEval --> PlotChart
    end
```

**Key Implementation Notes:**
- Uses `DistributedSampler` for multi-GPU data distribution
- Implements gradient accumulation through `GradScaler` for mixed-precision
- Supports selective parameter training for motion modules via `trainable_modules`
- Validates synchronization quality using `SyncNetEval` and `SyncNetDetector`
- Generates validation videos at configurable intervals

Sources: [scripts/train_unet.py:61-65](), [scripts/train_unet.py:148-158](), [scripts/train_unet.py:170-172](), [scripts/train_unet.py:224-225](), [scripts/train_unet.py:256-258](), [scripts/train_unet.py:427-440](), [scripts/train_unet.py:452-498]()

## 3. SyncNet Training

SyncNet is a network used to measure audio-visual synchronization confidence. It's trained separately and then used to supervise UNet training through the sync loss component.

### 3.1 SyncNet Architecture and Integration

The `StableSyncNet` model processes both visual and audio inputs to produce embeddings that should be similar when synchronized:

### SyncNet Integration in UNet Training

```mermaid
flowchart TD
    subgraph "SyncNet Usage in UNet Training"
        subgraph "SyncNet Loading"
            SyncNetConfig["OmegaConf.load(syncnet_config_path)"] --> StableSyncNet["StableSyncNet()"]
            CheckpointLoad["torch.load(inference_ckpt_path)"] --> StateDict["load_state_dict()"]
            StateDict --> SyncNetModel["syncnet.requires_grad_(False)"]
        end
        
        subgraph "Forward Pass"
            PredPixels["pred_pixel_values"] --> Interpolate["F.interpolate() to syncnet resolution"]
            Interpolate --> Rearrange["rearrange() to (b, f*c, h, w)"]
            MelSpec["mel (audio)"] --> SyncNetForward["syncnet(syncnet_input, mel)"]
            Rearrange --> SyncNetForward
            
            SyncNetForward --> VisionEmbeds["vision_embeds"]
            SyncNetForward --> AudioEmbeds["audio_embeds"]
            
            VisionEmbeds --> CosineLoss["cosine_loss(vision_embeds, audio_embeds, ones_tensor)"]
            AudioEmbeds --> CosineLoss
            CosineLoss --> SyncLoss["sync_loss"]
        end
        
        subgraph "Configuration"
            LowerHalf["config.data.lower_half"] --> CropInput["Crop to lower half"]
            Resolution["config.data.resolution"] --> ResolutionMatch["Resolution matching"]
        end
    end
```

### 3.2 SyncNet Training Process

The SyncNet training process learns synchronized representations:

**Training Components:**
- **Visual Encoder**: Processes video frames to extract visual features
- **Audio Encoder**: Processes mel spectrograms to extract audio features  
- **Embedding Space**: Both modalities map to shared embedding space
- **Cosine Loss**: Measures similarity between synchronized audio-visual pairs

**Training Objective:**
- Synchronized pairs should have high cosine similarity (near 1.0)
- Non-synchronized pairs should have low cosine similarity
- The trained model provides supervision signal for UNet training

**Integration Details:**
- SyncNet is loaded with `gradient_checkpointing=True` for memory efficiency
- Model weights are frozen during UNet training (`requires_grad_(False)`)
- Supports resolution matching and lower-half cropping for different input formats
- Uses `cosine_loss` utility function for embedding comparison

Sources: [scripts/train_unet.py:132-146](), [scripts/train_unet.py:392-413](), [scripts/train_unet.py:400-402](), [scripts/train_unet.py:406-408]()

## 4. Training Execution

### 4.1 Prerequisites

Before running training, ensure the following prerequisites are met:

1. **Processed Data**: Complete the data processing pipeline (see [Data Preprocessing Pipeline](#4))
2. **Model Checkpoints**: Required pretrained models and auxiliary components
3. **Hardware Requirements**: Appropriate GPU hardware based on configuration

### 4.2 Required Checkpoints and Models

The training system requires several pretrained components:

| Component | Path | Purpose |
|-----------|------|---------|
| **VAE** | `stabilityai/sd-vae-ft-mse` | Latent space encoding/decoding |
| **Whisper** | `checkpoints/whisper/tiny.pt` or `small.pt` | Audio feature extraction |
| **SyncNet** | `checkpoints/auxiliary/syncnet_v2.model` | Sync evaluation |
| **StableSyncNet** | From `syncnet_config_path` | Sync loss supervision |

### 4.3 UNet Training Execution

### Training Script Execution

```bash
# Single GPU training
torchrun --nnodes=1 --nproc_per_node=1 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage1_512.yaml"

# Multi-GPU training  
torchrun --nnodes=1 --nproc_per_node=4 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage2_512.yaml"
```

### Training Process Flow

```mermaid
flowchart TD
    subgraph "Training Execution Flow"
        ConfigLoad["OmegaConf.load(unet_config_path)"] --> InitDist["init_dist()"]
        InitDist --> SetupLogging["logging.basicConfig()"]
        SetupLogging --> CreateDirs["Create output directories"]
        CreateDirs --> LoadModels["Load VAE, UNet, SyncNet, Audio2Feature"]
        
        LoadModels --> DatasetSetup["UNetDataset + DistributedSampler"]
        DatasetSetup --> OptimizerSetup["AdamW + LR Scheduler"]
        OptimizerSetup --> DDPWrap["DistributedDataParallel(unet)"]
        
        DDPWrap --> TrainingLoop["Training Loop"]
        TrainingLoop --> CheckpointSave["Save checkpoints every save_ckpt_steps"]
        CheckpointSave --> ValidationRun["Run validation pipeline"]
        ValidationRun --> SyncEval["Evaluate sync confidence"]
        SyncEval --> PlotResults["Plot loss charts"]
        
        PlotResults --> ContinueTraining["Continue training"]
        ContinueTraining --> TrainingLoop
        
        TrainingLoop --> MaxSteps["global_step >= max_train_steps"]
        MaxSteps --> Cleanup["dist.destroy_process_group()"]
    end
```

### 4.4 Configuration and Monitoring

**Key Configuration Parameters:**
- `config.data.train_data_dir`: Processed training data directory
- `config.data.batch_size`: Batch size per GPU
- `config.run.max_train_steps`: Maximum training steps
- `config.ckpt.save_ckpt_steps`: Checkpoint saving frequency
- `config.data.val_video_path`: Validation video for monitoring

**Training Outputs:**
- Checkpoints saved to `{output_dir}/checkpoints/checkpoint-{step}.pt`
- Validation videos in `{output_dir}/val_videos/`
- Sync confidence plots in `{output_dir}/sync_conf_results/`

**Monitoring Progress:**
- Training loss displayed via `tqdm` progress bar
- Validation videos generated at checkpoint intervals
- Sync confidence evaluation using `SyncNetEval` and `SyncNetDetector`
- Loss charts plotted using `plot_loss_chart` utility

Sources: [train_unet.sh:3-4](), [scripts/train_unet.py:509-519](), [scripts/train_unet.py:70-90](), [scripts/train_unet.py:452-498]()

## 5. Technical Requirements and Considerations

Training LatentSync models requires substantial computational resources:

| Component | Stage 1 | Stage 2 | Stage 2 Efficient |
|-----------|---------|---------|-------------------|
| VRAM Required | 23 GB | 30 GB | 20 GB |
| GPU Recommendation | RTX 3090 or better | A6000 or better | RTX 3090 |
| Training Time | Moderate | Long | Moderate-Long |

Key optimizations to consider:

1. **Efficient Stage 2**: If you have limited GPU resources, consider using the efficient Stage 2 configuration
2. **Mixed-Precision Training**: Enable mixed-precision training to reduce memory usage
3. **Gradient Checkpointing**: Already enabled in the codebase to reduce memory requirements
4. **Batch Size Adjustment**: Adjust batch size based on available memory

Sources: [README.md:162-167](), [scripts/train_unet.py:170-172](), [scripts/train_unet.py:257-258]()

---

# Page: UNet Training

# UNet Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- configs/unet/stage1.yaml
- configs/unet/stage2.yaml
- configs/unet/stage2_efficient.yaml
- docs/changelog_v1.6.md
- scripts/train_unet.py
- train_unet.sh

</details>



This document covers the training process for the UNet3D model in LatentSync, which is the core diffusion model responsible for generating lip-synced video content. The training process involves multiple stages with different configurations and loss functions to achieve high-quality audio-visual synchronization.

For information about SyncNet training, see [SyncNet Training](#5.2). For general system architecture details, see [System Architecture](#2).

## Training Overview

The UNet training process in LatentSync follows a multi-stage approach implemented in [scripts/train_unet.py](). The training leverages distributed computing, mixed precision training, and gradient checkpointing to efficiently train the 3D UNet model on video sequences.

**Training Stages:**
- **Stage 1**: Basic UNet training without motion modules or synchronization losses
- **Stage 2**: Advanced training with motion modules, SyncNet integration, and pixel-space supervision
- **Stage 2 Efficient**: Memory-optimized version of Stage 2 with selective module training

Sources: [scripts/train_unet.py:1-520](), [configs/unet/stage1.yaml:1-97](), [configs/unet/stage2.yaml:1-100]()

## Model Components and Architecture

The training process involves several key components that work together to enable audio-driven video generation:

### Training Components Diagram
```mermaid
graph TB
    subgraph "Core Models"
        UNet3D["UNet3DConditionModel<br/>scripts/train_unet.py:126"]
        VAE["AutoencoderKL<br/>scripts/train_unet.py:95"]
        AudioEncoder["Audio2Feature<br/>scripts/train_unet.py:118"]
        SyncNet["StableSyncNet<br/>scripts/train_unet.py:136"]
        Scheduler["DDIMScheduler<br/>scripts/train_unet.py:93"]
    end
    
    subgraph "Loss Functions"
        ReconLoss["F.mse_loss<br/>scripts/train_unet.py:360"]
        PerceptualLoss["lpips.LPIPS<br/>scripts/train_unet.py:209"]
        SyncLoss["cosine_loss<br/>scripts/train_unet.py:411"]
        TrepaLoss["TREPALoss<br/>scripts/train_unet.py:212"]
    end
    
    subgraph "Training Infrastructure"
        DDP["DistributedDataParallel<br/>scripts/train_unet.py:224"]
        Dataset["UNetDataset<br/>scripts/train_unet.py:174"]
        Optimizer["torch.optim.AdamW<br/>scripts/train_unet.py:163"]
        LRScheduler["get_scheduler<br/>scripts/train_unet.py:201"]
    end
    
    Dataset --> UNet3D
    AudioEncoder --> UNet3D
    VAE --> UNet3D
    UNet3D --> ReconLoss
    UNet3D --> PerceptualLoss
    SyncNet --> SyncLoss
    UNet3D --> TrepaLoss
    
    DDP --> UNet3D
    Optimizer --> UNet3D
    LRScheduler --> Optimizer
```

Sources: [scripts/train_unet.py:93-224](), [latentsync/models/unet.py](), [latentsync/models/stable_syncnet.py]()

## Training Stages Configuration

### Stage 1 Training

Stage 1 focuses on basic diffusion model training without temporal consistency or audio-visual synchronization:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `use_motion_module` | `false` | Trains base 3D UNet without temporal modules |
| `pixel_space_supervise` | `false` | Operates in latent space only |
| `use_syncnet` | `false` | No audio-visual synchronization loss |
| `recon_loss_weight` | `1.0` | Primary reconstruction loss |
| `perceptual_loss_weight` | `0.1` | LPIPS perceptual loss |
| `trepa_loss_weight` | `10.0` | Temporal consistency loss |

### Stage 2 Training

Stage 2 introduces motion modules and synchronization losses for enhanced temporal consistency:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `use_motion_module` | `true` | Enables temporal attention modules |
| `pixel_space_supervise` | `true` | Adds pixel-space supervision |
| `use_syncnet` | `true` | Enables audio-visual sync loss |
| `sync_loss_weight` | `0.05` | Audio-visual synchronization |
| `trainable_modules` | `["motion_modules.", "attentions."]` | Selective parameter training |

### Stage 2 Efficient Training

Optimized version of Stage 2 with reduced memory usage:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `motion_module_decoder_only` | `true` | Motion modules only in decoder |
| `trainable_modules` | `["motion_modules.", "attn2."]` | Cross-attention only |
| `trepa_loss_weight` | `0` | Disabled for efficiency |

Sources: [configs/unet/stage1.yaml:24-97](), [configs/unet/stage2.yaml:24-100](), [configs/unet/stage2_efficient.yaml:24-100]()

## Training Process Flow

### Training Loop Implementation
```mermaid
flowchart TD
    Init["Initialize Components<br/>scripts/train_unet.py:60-130"]
    LoadData["Load Batch Data<br/>scripts/train_unet.py:263-287"]
    EncodeLatents["VAE Encode to Latents<br/>scripts/train_unet.py:299-316"]
    AddNoise["Add Noise (Forward Diffusion)<br/>scripts/train_unet.py:318-342"]
    UNetForward["UNet Forward Pass<br/>scripts/train_unet.py:357"]
    
    subgraph "Loss Computation"
        ReconLoss["Reconstruction Loss<br/>scripts/train_unet.py:359-362"]
        PercLoss["Perceptual Loss<br/>scripts/train_unet.py:372-378"]
        SyncLoss["SyncNet Loss<br/>scripts/train_unet.py:392-413"]
        TrepaLoss["TREPA Loss<br/>scripts/train_unet.py:381-390"]
        CombineLoss["Combine Losses<br/>scripts/train_unet.py:415-420"]
    end
    
    Backward["Backward Pass<br/>scripts/train_unet.py:424-440"]
    UpdateLR["Update Learning Rate<br/>scripts/train_unet.py:445"]
    Validate["Validation & Checkpointing<br/>scripts/train_unet.py:452-498"]
    
    Init --> LoadData
    LoadData --> EncodeLatents
    EncodeLatents --> AddNoise
    AddNoise --> UNetForward
    UNetForward --> ReconLoss
    UNetForward --> PercLoss
    UNetForward --> SyncLoss
    UNetForward --> TrepaLoss
    ReconLoss --> CombineLoss
    PercLoss --> CombineLoss
    SyncLoss --> CombineLoss
    TrepaLoss --> CombineLoss
    CombineLoss --> Backward
    Backward --> UpdateLR
    UpdateLR --> Validate
    Validate --> LoadData
```

Sources: [scripts/train_unet.py:259-507]()

## Loss Functions

### Reconstruction Loss
The primary loss function using MSE between predicted and target noise:
```python
recon_loss = F.mse_loss(pred_noise.float(), target.float(), reduction="mean")
```

### Perceptual Loss
LPIPS loss computed on the lower half of decoded frames for facial region focus:
```python
lpips_loss = lpips_loss_func(pred_pixel_values_perceptual.float(), gt_pixel_values_perceptual.float()).mean()
```

### Synchronization Loss
Cosine similarity loss between visual and audio embeddings from SyncNet:
```python
sync_loss = cosine_loss(vision_embeds.float(), audio_embeds.float(), ones_tensor).mean()
```

### TREPA Loss
Temporal consistency loss for maintaining coherent motion across frames:
```python
trepa_loss = trepa_loss_func(trepa_pred_pixel_values, trepa_gt_pixel_values)
```

Sources: [scripts/train_unet.py:359-420](), [latentsync/utils/util.py](), [latentsync/trepa/loss.py]()

## Training Configuration

### Model Architecture Configuration

The UNet3D model configuration defines the network structure:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `in_channels` | `13` | Input channels (noisy latents + mask + reference) |
| `out_channels` | `4` | Output channels for latent space |
| `block_out_channels` | `[320, 640, 1280, 1280]` | Channel progression through blocks |
| `cross_attention_dim` | `384` or `768` | Audio conditioning dimension |
| `down_block_types` | `["CrossAttnDownBlock3D", ...]` | Downsampling block types |
| `up_block_types` | `["UpBlock3D", ...]` | Upsampling block types |

### Training Configuration

| Parameter | Value | Description |
|-----------|-------|-------------|
| `batch_size` | `1-4` | Batch size per GPU |
| `num_frames` | `16` | Video sequence length |
| `resolution` | `256` or `512` | Video resolution |
| `max_train_steps` | `10000000` | Maximum training steps |
| `lr` | `1e-5` | Learning rate |
| `mixed_precision_training` | `true` | Enable FP16 training |
| `enable_gradient_checkpointing` | `true` | Memory optimization |

Sources: [configs/unet/stage1.yaml:48-97](), [configs/unet/stage2.yaml:51-100]()

## Running Training

### Basic Training Command
```bash
torchrun --nnodes=1 --nproc_per_node=1 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage1.yaml"
```

### Multi-GPU Training
```bash
torchrun --nnodes=1 --nproc_per_node=8 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage2.yaml"
```

### Training Process
1. **Initialization**: Distributed training setup and model loading [scripts/train_unet.py:60-130]()
2. **Data Loading**: UNetDataset with distributed sampling [scripts/train_unet.py:174-193]()
3. **Training Loop**: Forward pass, loss computation, backward pass [scripts/train_unet.py:259-447]()
4. **Validation**: Periodic validation and checkpoint saving [scripts/train_unet.py:452-498]()
5. **Monitoring**: SyncNet confidence evaluation and loss plotting [scripts/train_unet.py:488-497]()

Sources: [train_unet.sh:1-5](), [scripts/train_unet.py:509-520]()

## Validation and Checkpointing

During training, the system performs regular validation by:
- Generating sample videos using the current model state
- Evaluating synchronization confidence with SyncNet
- Saving model checkpoints at configured intervals
- Plotting training metrics and sync confidence charts

The validation pipeline uses the `LipsyncPipeline` class to generate videos and the `SyncNetEval` model to compute synchronization scores.

Sources: [scripts/train_unet.py:214-221](), [scripts/train_unet.py:452-498](), [eval/syncnet.py](), [eval/eval_sync_conf.py]()

---

# Page: SyncNet Training

# SyncNet Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- configs/syncnet/syncnet_16_pixel.yaml
- docs/changelog_v1.5.md
- docs/syncnet_arch.md
- latentsync/models/stable_syncnet.py

</details>



This document explains the training process for SyncNet, a crucial component of the LatentSync system that measures the synchronization quality between audio and visual lip movements. SyncNet plays a dual role in the system: it's used as an evaluator during inference to assess lip-sync quality, and its training loss is also utilized during UNet training to produce better lip synchronization. For information about UNet training, see [UNet Training](#5.1).

## Overview

SyncNet is an audio-visual synchronization model that learns to discriminate whether a given audio segment matches a corresponding video segment showing a person speaking. It achieves this through a contrastive learning approach, where its two encoders (audio and visual) produce embeddings that should be similar for matching pairs and dissimilar for non-matching pairs.

The `StableSyncNet` class implements the core architecture with separate `DownEncoder2D` instances for audio and visual processing. The model outputs normalized embeddings that are compared using cosine similarity.

```mermaid
flowchart LR
    subgraph "StableSyncNet Forward Process"
        direction TB
        video_input["video_frames\n(b, f*c, h, w)"] --> visual_encoder["DownEncoder2D\n(visual_encoder)"]
        audio_input["audio_mel\n(b, 1, 80, 52)"] --> audio_encoder["DownEncoder2D\n(audio_encoder)"]
        
        visual_encoder --> vis_embeds["vision_embeds\n(b, 2048, 1, 1)"]
        audio_encoder --> aud_embeds["audio_embeds\n(b, 2048, 1, 1)"]
        
        vis_embeds --> vis_flatten["reshape + F.normalize"]
        aud_embeds --> aud_flatten["reshape + F.normalize"]
        
        vis_flatten --> vis_norm["vision_embeds\n(b, 2048)"]
        aud_flatten --> aud_norm["audio_embeds\n(b, 2048)"]
        
        vis_norm --> cosine_sim["torch.cosine_similarity"]
        aud_norm --> cosine_sim
        
        cosine_sim --> sync_loss["cosine_loss"]
        labels["labels\n(1=sync, 0=async)"] --> sync_loss
    end
```

Sources: [latentsync/models/stable_syncnet.py:28-62]()

## Dataset Preparation and Configuration

SyncNet training uses preprocessed video data and audio mel spectrograms. The training configuration is defined in YAML files that specify data paths, model architecture, and training parameters.

### Training Configuration

The `configs/syncnet/syncnet_16_pixel.yaml` configuration file defines the complete training setup:

```mermaid
flowchart TD
    subgraph "SyncNet Training Configuration"
        config_file["syncnet_16_pixel.yaml"] --> model_config["model:\n- audio_encoder config\n- visual_encoder config"]
        config_file --> data_config["data:\n- train_fileslist\n- audio_mel_cache_dir\n- batch_size: 256\n- num_frames: 16"]
        config_file --> training_config["run:\n- max_train_steps\n- validation_steps: 2500\n- mixed_precision_training"]
        config_file --> optimizer_config["optimizer:\n- lr: 1e-5\n- max_grad_norm: 1.0"]
        
        model_config --> StableSyncNet["StableSyncNet\ninitialization"]
        data_config --> dataloader["DataLoader\ncreation"]
        training_config --> trainer["Training loop"]
        optimizer_config --> AdamW["AdamW optimizer"]
    end
```

### Key Configuration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `data.batch_size` | 256 | Samples per training batch |
| `data.num_frames` | 16 | Number of video frames per sample |
| `data.resolution` | 256 | Frame resolution for processing |
| `data.lower_half` | true | Use only lower half of face |
| `data.latent_space` | false | Train in pixel space vs latent space |
| `optimizer.lr` | 1e-5 | Learning rate for AdamW optimizer |
| `run.validation_steps` | 2500 | Steps between validation runs |
| `ckpt.save_ckpt_steps` | 2500 | Steps between checkpoint saves |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:1-46]()

## Model Architecture

The `StableSyncNet` class consists of two parallel `DownEncoder2D` instances that process audio and visual inputs separately. Each encoder uses a series of `ResnetBlock2D` and optional `AttentionBlock2D` layers.

### Visual Encoder Architecture

The visual encoder processes stacked video frames:

- **Input**: `(B, F*C, H, W)` where F=16 frames, C=3 channels (RGB), H=W=256
- **Architecture**: `DownEncoder2D` with configurable blocks
- **Downsampling**: Progressive spatial reduction via `downsample_factors`
- **Output**: 2048-dimensional feature map reduced to `(B, 2048, 1, 1)`

### Audio Encoder Architecture  

The audio encoder processes mel spectrograms:

- **Input**: `(B, 1, 80, 52)` mel spectrogram
- **Architecture**: `DownEncoder2D` with different channel progression
- **Downsampling**: Configured to reduce to `(B, 2048, 1, 1)`
- **Output**: 2048-dimensional feature map

```mermaid
flowchart TB
    subgraph "StableSyncNet Implementation Details"
        direction TB
        
        subgraph "DownEncoder2D Components"
            conv_in["nn.Conv2d\n(conv_in)"] --> down_blocks["nn.ModuleList\n(down_blocks)"]
            down_blocks --> resnet_block["ResnetBlock2D\n+ downsample_conv"]
            down_blocks --> attn_block["AttentionBlock2D\n(optional)"]
            resnet_block --> norm_out["nn.GroupNorm\n(norm_out)"]
            attn_block --> norm_out
            norm_out --> act_fn_out["nn.ReLU\n(act_fn_out)"]
        end
        
        subgraph "Visual Encoder Config"
            vis_config["visual_encoder:\n- in_channels: 48\n- block_out_channels: [64,128,256,256,512,1024,2048,2048]\n- downsample_factors: [[1,2],2,2,2,2,2,2,2]"]
        end
        
        subgraph "Audio Encoder Config"
            aud_config["audio_encoder:\n- in_channels: 1\n- block_out_channels: [32,64,128,256,512,1024,2048]\n- downsample_factors: [[2,1],2,2,1,2,2,[2,3]]"]
        end
        
        vis_config --> visual_encoder_instance["DownEncoder2D\n(visual_encoder)"]
        aud_config --> audio_encoder_instance["DownEncoder2D\n(audio_encoder)"]
        
        visual_encoder_instance --> vis_embedding["vision_embeds\n(b, 2048, 1, 1)"]
        audio_encoder_instance --> aud_embedding["audio_embeds\n(b, 2048, 1, 1)"]
        
        vis_embedding --> normalize["F.normalize(p=2, dim=1)"]
        aud_embedding --> normalize
    end
```

### Architecture Customization

The encoder architectures are fully configurable through the YAML configuration:

- **`block_out_channels`**: Channel progression for each downsampling stage
- **`downsample_factors`**: Spatial reduction factors (can be tuple for asymmetric downsampling)
- **`attn_blocks`**: Binary mask indicating which blocks include self-attention
- **`dropout`**: Dropout rate for regularization

Sources: [latentsync/models/stable_syncnet.py:28-233](), [configs/syncnet/syncnet_16_pixel.yaml:1-13](), [docs/syncnet_arch.md:1-27]()

## Training Process

SyncNet training follows a contrastive learning approach using cosine similarity between normalized audio and visual embeddings. The training script implements gradient checkpointing and mixed precision training for memory efficiency.

```mermaid
flowchart TD
    subgraph "Training Script Flow"
        config_yaml["syncnet_16_pixel.yaml"] --> parse_config["parse_config()"]
        parse_config --> setup_model["StableSyncNet(\nconfig['model'],\ngradient_checkpointing=True)"]
        parse_config --> setup_data["create_dataloader()"]
        setup_model --> setup_optimizer["torch.optim.AdamW(\nparams, lr=1e-5)"]
        
        setup_data --> training_loop["Training Loop"]
        setup_optimizer --> training_loop
        
        training_loop --> forward_pass["model(image_sequences,\naudio_sequences)"]
        forward_pass --> compute_loss["cosine_loss(\nvision_embeds,\naudio_embeds, labels)"]
        compute_loss --> backward["loss.backward()"]
        backward --> clip_grad["torch.nn.utils.clip_grad_norm_(\nparams, max_norm=1.0)"]
        clip_grad --> optimizer_step["optimizer.step()"]
        
        optimizer_step --> |"Every validation_steps"| validate["validate_model()"]
        optimizer_step --> |"Every save_ckpt_steps"| save_checkpoint["save_checkpoint()"]
        save_checkpoint --> plot_loss["plot_loss_chart()"]
    end
```

### Training Configuration and Memory Optimization

The training process incorporates several memory optimization techniques:

| Feature | Implementation | Configuration |
|---------|---------------|---------------|
| **Gradient Checkpointing** | `torch.utils.checkpoint.checkpoint()` | Enabled in `DownEncoder2D.forward()` |
| **Mixed Precision** | `torch.cuda.amp.GradScaler()` | `run.mixed_precision_training: true` |
| **Gradient Clipping** | `torch.nn.utils.clip_grad_norm_()` | `optimizer.max_grad_norm: 1.0` |
| **Batch Size** | Large batch training | `data.batch_size: 256` |
| **Accumulation** | Gradient accumulation | `data.gradient_accumulation_steps: 1` |

### Loss Function Implementation

The training uses cosine similarity loss with positive and negative pairs:

```mermaid
flowchart TB
    subgraph "Cosine Loss Computation"
        vision_embeds["vision_embeds\n(b, 2048)"] --> cosine_sim["torch.cosine_similarity(\nvision_embeds, audio_embeds,\ndim=1)"]
        audio_embeds["audio_embeds\n(b, 2048)"] --> cosine_sim
        
        cosine_sim --> cos_values["cos_sim\n(b,)"]
        labels["labels\n(b,) [0 or 1]"] --> loss_calc["Cosine Loss:\npositive: 1 - cos_sim\nnegative: max(0, cos_sim - margin)"]
        cos_values --> loss_calc
        
        loss_calc --> final_loss["loss.mean()"]
    end
```

The loss encourages high similarity for matching pairs (label=1) and low similarity for non-matching pairs (label=0).

### Validation and Checkpointing

Training includes periodic validation and checkpoint saving:

- **Validation**: Runs every `validation_steps` (2500) on separate validation data
- **Checkpointing**: Model state saved every `save_ckpt_steps` (2500) 
- **Monitoring**: Loss charts plotted and saved for training visualization
- **Resume**: Training can resume from saved checkpoints via `ckpt.resume_ckpt_path`

Sources: [configs/syncnet/syncnet_16_pixel.yaml:15-46](), [latentsync/models/stable_syncnet.py:223-227]()

## Pixel Space vs. Latent Space Training

SyncNet can be trained in either pixel space or latent space:

1. **Pixel Space**: Processes raw RGB pixel values of video frames
   - Input shape: `(batch_size, num_frames*3, height, width)`
   - Default configuration in `syncnet_16_pixel.yaml`

2. **Latent Space**: Processes latent representations encoded by a VAE
   - Input shape: `(batch_size, num_frames*latent_channels, latent_height, latent_width)`
   - Useful when integrating with latent diffusion models
   - Requires configuring `latent_space: true` and providing a VAE model

The choice between pixel and latent space affects model architecture, particularly the input channels of the visual encoder.

Sources: [scripts/train_syncnet.py:174-202](), [docs/syncnet_arch.md:19-27]()

## Using Trained SyncNet Models

After training, the SyncNet model serves two main purposes in the LatentSync system:

1. **Evaluation**: Measures the synchronization quality between generated lip movements and audio
2. **Training Signal**: Provides a loss term for UNet training to guide lip synchronization

The trained model is saved as checkpoints during training and can be loaded for these purposes later.

Sources: [scripts/train_syncnet.py:254-266]()

---

# Page: Inference

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- latentsync/pipelines/lipsync_pipeline.py
- scripts/inference.py

</details>



This document covers the inference system for LatentSync, which enables generating lip-synced videos from input video and audio files using trained models. The inference system processes input media through a multi-stage pipeline involving audio feature extraction, face alignment, latent diffusion, and video reconstruction.

For training models, see [Training](#5). For specific inference interfaces, see [Command Line Interface](#6.1), [Gradio Web Interface](#6.2), and [Cog Deployment](#6.3).

## Overview

The LatentSync inference system is built around the `LipsyncPipeline` class, which orchestrates the entire lip-sync generation process. The pipeline takes a video file and audio file as inputs, processes them through multiple stages, and outputs a lip-synced video where the subject's mouth movements match the provided audio.

### Core Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        video_input["Input Video"] --> face_detection["Face Detection & Alignment"]
        audio_input["Input Audio"] --> audio_extraction["Audio Feature Extraction"]
        mask_image["mask.png"] --> image_processor["ImageProcessor"]
        face_detection --> image_processor
    end
    
    subgraph "Core Pipeline Components"
        audio_extraction --> audio2feature["Audio2Feature"]
        audio2feature --> whisper_embeddings["Whisper Embeddings"]
        image_processor --> vae_encoder["VAE Encoder"]
        vae_encoder --> latent_preparation["Latent Preparation"]
        whisper_embeddings --> unet_inference["UNet3DConditionModel"]
        latent_preparation --> unet_inference
        unet_inference --> diffusion_process["Diffusion Process"]
        diffusion_process --> vae_decoder["VAE Decoder"]
    end
    
    subgraph "Output Generation"
        vae_decoder --> face_restoration["Face Restoration"]
        face_restoration --> video_assembly["Video Assembly"]
        video_assembly --> synced_video["Lip-Synced Video"]
    end
    
    subgraph "Scheduler & Components"
        ddim_scheduler["DDIMScheduler"] --> diffusion_process
        autoencoder_kl["AutoencoderKL"] --> vae_encoder
        autoencoder_kl --> vae_decoder
    end
```

Sources: [latentsync/pipelines/lipsync_pipeline.py:43-115](), [scripts/inference.py:27-102]()

### Key Components

| Component | Class | Purpose |
|-----------|-------|---------|
| Pipeline | `LipsyncPipeline` | Main orchestrator for inference process |
| Audio Encoder | `Audio2Feature` | Extracts audio features using Whisper |
| UNet Model | `UNet3DConditionModel` | Core diffusion model for video generation |
| VAE | `AutoencoderKL` | Encodes/decodes between pixel and latent space |
| Scheduler | `DDIMScheduler` | Controls diffusion sampling process |
| Image Processor | `ImageProcessor` | Handles face alignment and restoration |

Sources: [latentsync/pipelines/lipsync_pipeline.py:46-59](), [scripts/inference.py:41-74]()

## Inference Data Flow

The inference process follows a structured pipeline where each stage transforms the data closer to the final output:

### Processing Pipeline

```mermaid
graph TD
    subgraph "Stage 1: Input Preparation"
        video_path["video_path"] --> read_video["read_video()"]
        audio_path["audio_path"] --> read_audio["read_audio()"]
        read_video --> video_frames["video_frames"]
        read_audio --> audio_samples["audio_samples"]
    end
    
    subgraph "Stage 2: Audio Processing"
        audio_samples --> audio2feat["audio2feat()"]
        audio2feat --> whisper_feature["whisper_feature"]
        whisper_feature --> feature2chunks["feature2chunks()"]
        feature2chunks --> whisper_chunks["whisper_chunks"]
    end
    
    subgraph "Stage 3: Face Processing"
        video_frames --> loop_video["loop_video()"]
        whisper_chunks --> loop_video
        loop_video --> affine_transform_video["affine_transform_video()"]
        affine_transform_video --> faces["faces"]
        affine_transform_video --> boxes["boxes"]
        affine_transform_video --> affine_matrices["affine_matrices"]
    end
    
    subgraph "Stage 4: Latent Preparation"
        faces --> prepare_masks_and_masked_images["prepare_masks_and_masked_images()"]
        prepare_masks_and_masked_images --> ref_pixel_values["ref_pixel_values"]
        prepare_masks_and_masked_images --> masked_pixel_values["masked_pixel_values"]
        prepare_masks_and_masked_images --> masks["masks"]
        prepare_latents["prepare_latents()"] --> latents["latents"]
    end
    
    subgraph "Stage 5: Diffusion Process"
        latents --> denoising_loop["Denoising Loop"]
        whisper_chunks --> denoising_loop
        ref_pixel_values --> denoising_loop
        masked_pixel_values --> denoising_loop
        masks --> denoising_loop
        denoising_loop --> decoded_latents["decoded_latents"]
    end
    
    subgraph "Stage 6: Video Reconstruction"
        decoded_latents --> paste_surrounding_pixels_back["paste_surrounding_pixels_back()"]
        paste_surrounding_pixels_back --> restore_video["restore_video()"]
        restore_video --> synced_video_frames["synced_video_frames"]
        synced_video_frames --> write_video["write_video()"]
    end
```

Sources: [latentsync/pipelines/lipsync_pipeline.py:312-478](), [latentsync/pipelines/lipsync_pipeline.py:364-478]()

## Denoising Loop Implementation

The core of the inference process is the denoising loop that iteratively refines the latent representation:

### Denoising Process

```mermaid
graph TD
    subgraph "Denoising Loop Iteration"
        timestep_t["timestep t"] --> scale_model_input["scheduler.scale_model_input()"]
        latents_input["latents"] --> scale_model_input
        scale_model_input --> unet_input["unet_input"]
        
        mask_latents["mask_latents"] --> concat_inputs["torch.cat()"]
        masked_image_latents["masked_image_latents"] --> concat_inputs
        ref_latents["ref_latents"] --> concat_inputs
        unet_input --> concat_inputs
        
        concat_inputs --> unet_forward["unet(input, t, encoder_hidden_states)"]
        audio_embeds["audio_embeds"] --> unet_forward
        
        unet_forward --> noise_pred["noise_pred"]
        noise_pred --> guidance_calculation["Classifier-Free Guidance"]
        guidance_calculation --> scheduler_step["scheduler.step()"]
        scheduler_step --> prev_sample["prev_sample"]
    end
    
    subgraph "Guidance Calculation"
        noise_pred --> chunk_2["chunk(2)"]
        chunk_2 --> noise_pred_uncond["noise_pred_uncond"]
        chunk_2 --> noise_pred_audio["noise_pred_audio"]
        noise_pred_uncond --> guidance_formula["uncond + guidance_scale * (audio - uncond)"]
        noise_pred_audio --> guidance_formula
        guidance_scale["guidance_scale"] --> guidance_formula
    end
```

Sources: [latentsync/pipelines/lipsync_pipeline.py:424-451](), [latentsync/pipelines/lipsync_pipeline.py:440-442]()

## Configuration and Model Loading

The inference system requires specific model configurations and checkpoints:

### Model Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cross_attention_dim` | Audio embedding dimension (384 or 768) | From config |
| `num_frames` | Number of frames to process per batch | 16 |
| `num_inference_steps` | Number of denoising steps | 20 |
| `guidance_scale` | Classifier-free guidance strength | 1.0 |
| `resolution` | Input/output video resolution | 256 or 512 |

### Required Model Files

```mermaid
graph LR
    subgraph "Model Checkpoints"
        unet_checkpoint["latentsync_unet.pt"] --> unet_model["UNet3DConditionModel"]
        whisper_tiny["whisper/tiny.pt"] --> audio_encoder_384["Audio2Feature (384 dim)"]
        whisper_small["whisper/small.pt"] --> audio_encoder_768["Audio2Feature (768 dim)"]
        vae_checkpoint["sd-vae-ft-mse"] --> vae_model["AutoencoderKL"]
        scheduler_config["configs/scheduler_config.json"] --> scheduler["DDIMScheduler"]
        mask_image["mask.png"] --> image_processor["ImageProcessor"]
    end
    
    subgraph "Pipeline Assembly"
        unet_model --> lipsync_pipeline["LipsyncPipeline"]
        audio_encoder_384 --> lipsync_pipeline
        audio_encoder_768 --> lipsync_pipeline
        vae_model --> lipsync_pipeline
        scheduler --> lipsync_pipeline
        image_processor --> lipsync_pipeline
    end
```

Sources: [scripts/inference.py:41-74](), [scripts/inference.py:43-49]()

## Performance Optimizations

The inference system includes several optimization techniques:

### DeepCache Integration

DeepCache acceleration can be enabled to speed up inference by caching intermediate computations:

```python
# DeepCache configuration
cache_interval = 3
cache_branch_id = 0
```

### Memory Management

- VAE slicing for reduced memory usage: `enable_vae_slicing()`
- Float16 precision on supported GPUs
- Batch processing for long audio sequences
- Video looping for audio longer than video

### Video Processing Optimizations

- Face detection and alignment preprocessing
- Efficient affine transformation caching
- Parallel processing support for multi-frame batches

Sources: [scripts/inference.py:76-80](), [latentsync/pipelines/lipsync_pipeline.py:121-125](), [latentsync/pipelines/lipsync_pipeline.py:281-310]()

## Input/Output Specifications

### Input Requirements

| Input Type | Format | Requirements |
|------------|--------|-------------|
| Video | MP4, AVI, MOV | Contains visible face, 25 FPS recommended |
| Audio | WAV, MP3 | 16 kHz sample rate, clear speech |
| Resolution | 256x256 or 512x512 | Square aspect ratio |

### Output Format

The system outputs an MP4 video file with:
- Synchronized lip movements matching input audio
- Preserved video quality and facial features
- Combined audio and video tracks
- Same frame rate as input video

Sources: [latentsync/pipelines/lipsync_pipeline.py:315-332](), [latentsync/pipelines/lipsync_pipeline.py:472-477]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference.sh
- scripts/inference.py

</details>



This page documents the command line interface (CLI) for running lip synchronization inference with LatentSync. The CLI provides a straightforward way to process videos through the LatentSync pipeline without requiring a graphical interface. For information about using the web-based interface, see [Gradio Web Interface](#6.2).

## Overview

The LatentSync CLI enables users to generate lip-synchronized videos by providing an input video and an audio source. The system will then process these inputs through the audio-conditioned latent diffusion model to create a new video with precisely synchronized lip movements while preserving the original video's characteristics.

```mermaid
flowchart LR
    subgraph "CLI Components"
        inference_script["scripts.inference"]
        inference_sh["inference.sh"]
    end
    
    subgraph "Core Pipeline"
        lipsync_pipeline["LipsyncPipeline"]
        unet["UNet3DConditionModel"]
        vae["AutoencoderKL"]
        audio_encoder["Audio2Feature/Whisper"]
        scheduler["DDIMScheduler"]
    end
    
    input_video["Input Video"]
    input_audio["Input Audio"]
    config["UNet Configuration"]
    checkpoint["Model Checkpoint"]
    output_video["Output Video"]
    
    inference_sh --> inference_script
    
    input_video --> inference_script
    input_audio --> inference_script
    config --> inference_script
    checkpoint --> inference_script
    
    inference_script --> lipsync_pipeline
    
    lipsync_pipeline --> |contains| unet
    lipsync_pipeline --> |contains| vae
    lipsync_pipeline --> |contains| audio_encoder
    lipsync_pipeline --> |contains| scheduler
    
    lipsync_pipeline --> output_video
```

Sources: [scripts/inference.py:67-74](), [inference.sh:1-11]()

## Basic Usage

The simplest way to use the LatentSync CLI is through the provided `inference.sh` script:

```bash
./inference.sh
```

This script runs with default parameters, processing the demo video and audio files included in the repository. For custom inputs, you can either modify the script or run the Python module directly with your own parameters.

Sources: [inference.sh:1-11](), [README.md:120-122]()

## Command Line Arguments

The CLI accepts the following arguments:

| Argument | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `--unet_config_path` | string | No | "configs/unet.yaml" | Path to UNet configuration file |
| `--inference_ckpt_path` | string | Yes | - | Path to the model checkpoint |
| `--video_path` | string | Yes | - | Path to input video file |
| `--audio_path` | string | Yes | - | Path to input audio file |
| `--video_out_path` | string | Yes | - | Path to save the output video |
| `--inference_steps` | integer | No | 20 | Number of denoising steps |
| `--guidance_scale` | float | No | 1.0 | Guidance scale for generation |
| `--seed` | integer | No | 1247 | Random seed for reproducibility |

Sources: [scripts/inference.py:98-107]()

## Custom Command Execution

To run the CLI with custom parameters, you can execute the Python module directly:

```bash
python -m scripts.inference \
    --unet_config_path "configs/unet/stage2.yaml" \
    --inference_ckpt_path "checkpoints/latentsync_unet.pt" \
    --video_path "path/to/your/video.mp4" \
    --audio_path "path/to/your/audio.wav" \
    --video_out_path "path/to/output/video.mp4" \
    --inference_steps 30 \
    --guidance_scale 2.0 \
    --seed 42
```

Sources: [scripts/inference.py:98-107](), [inference.sh:3-10]()

## Parameter Optimization

You can adjust certain parameters to achieve better results with your specific inputs:

- **Inference Steps (`--inference_steps`)**: Controls the number of denoising steps.
  - Range: 20-50
  - Higher values improve visual quality but increase generation time
  
- **Guidance Scale (`--guidance_scale`)**: Controls how strongly the diffusion process follows the audio guidance.
  - Range: 1.0-3.0
  - Higher values improve lip-sync accuracy but may cause video distortion or jitter

Sources: [README.md:126-128]()

## System Architecture and Data Flow

When you run the CLI, the system processes your inputs through several components to generate the lip-synchronized output:

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        inference_py["scripts.inference.py"]
        arg_parser["ArgumentParser"]
        config_loader["OmegaConf.load"]
    end
    
    subgraph "Model Initialization"
        audio_encoder["Audio2Feature"]
        vae["AutoencoderKL"]
        unet["UNet3DConditionModel"]
        scheduler["DDIMScheduler"]
        pipeline["LipsyncPipeline"]
    end
    
    subgraph "Inference Process"
        video_processing["Process Video Frames"]
        audio_processing["Process Audio"]
        latent_encoding["VAE Encoding"]
        denoising["UNet Denoising"]
        latent_decoding["VAE Decoding"]
        video_generation["Generate Output Video"]
    end
    
    inputs["Input Arguments"]
    seed["Random Seed"]
    output["Output Video"]
    
    inputs --> arg_parser
    arg_parser --> inference_py
    config_loader --> inference_py
    inference_py --> audio_encoder
    inference_py --> vae
    inference_py --> unet
    inference_py --> scheduler
    
    audio_encoder --> pipeline
    vae --> pipeline
    unet --> pipeline
    scheduler --> pipeline
    
    seed --> pipeline
    
    pipeline --> video_processing
    pipeline --> audio_processing
    video_processing --> latent_encoding
    audio_processing --> denoising
    latent_encoding --> denoising
    denoising --> latent_decoding
    latent_decoding --> video_generation
    video_generation --> output
```

Sources: [scripts/inference.py:26-95]()

## Resource Requirements

The CLI inference process requires approximately 7.8 GB of VRAM to run with the default settings. The exact requirements may vary based on the selected parameters and the resolution of the input video.

Sources: [README.md:106]()

## File Format Support

The system supports common video formats (e.g., MP4) for input and output. Audio should be provided in a standard format such as WAV. The output is always saved as an MP4 file.

Sources: [inference.sh:8-10]()

## Data Processing Details

During processing, the input video frames and audio are handled as follows:

1. The video frames are processed to detect faces
2. The detected faces undergo affine transformation
3. Audio is processed through the Whisper-based encoder to extract features
4. The UNet model combines the encoded frames and audio features 
5. The generated latents are decoded back to pixel space
6. The final video is reconstructed with synchronized lip movements

Sources: [scripts/inference.py:82-94]()

## Error Handling

The CLI includes basic error checking for input files:

- Checks if the provided video path exists
- Checks if the provided audio path exists
- Validates compatibility with the GPU (supports float16 when appropriate)

Sources: [scripts/inference.py:27-33]()

## Examples

### Basic Example

```bash
python -m scripts.inference \
    --unet_config_path "configs/unet/stage2.yaml" \
    --inference_ckpt_path "checkpoints/latentsync_unet.pt" \
    --video_path "assets/demo1_video.mp4" \
    --audio_path "assets/demo1_audio.wav" \
    --video_out_path "video_out.mp4"
```

### Higher Quality Generation

For higher quality output (at the cost of slower generation):

```bash
python -m scripts.inference \
    --unet_config_path "configs/unet/stage2.yaml" \
    --inference_ckpt_path "checkpoints/latentsync_unet.pt" \
    --video_path "input_video.mp4" \
    --audio_path "input_audio.wav" \
    --video_out_path "high_quality_output.mp4" \
    --inference_steps 50 \
    --guidance_scale 2.5
```

Sources: [inference.sh:3-10](), [README.md:126-128]()

---

# Page: Gradio Web Interface

# Gradio Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/inference_videos.py
- gradio_app.py

</details>



The Gradio Web Interface provides a user-friendly, browser-based tool for performing lip synchronization using LatentSync. This interface allows users to upload videos and audio files, adjust processing parameters, and view the resulting lip-synced videos without needing to use command-line tools. For command-line inference options, see [Command Line Interface](#6.1).

## Overview

The LatentSync Gradio Web Interface is implemented in `gradio_app.py` and provides a web-based frontend to the core LatentSync inference pipeline. It uses the same underlying `LipsyncPipeline` as the command-line interface but wraps it in an accessible web UI built with the Gradio framework.

### System Architecture

```mermaid
flowchart TD
    subgraph "gradio_app.py"
        GradioBlocks["gr.Blocks()"]
        ProcessVideo["process_video()"]
        CreateArgs["create_args()"]
    end
    
    subgraph "scripts.inference"
        MainInference["main()"]
    end
    
    subgraph "Core Pipeline"
        LipsyncPipeline["LipsyncPipeline"]
        UNet3D["UNet3DConditionModel"]
        VAE["AutoencoderKL"]
        Audio2Feature["Audio2Feature"]
    end
    
    GradioBlocks --> ProcessVideo
    ProcessVideo --> CreateArgs
    ProcessVideo --> MainInference
    MainInference --> LipsyncPipeline
    LipsyncPipeline --> UNet3D
    LipsyncPipeline --> VAE
    LipsyncPipeline --> Audio2Feature
```

Sources: [gradio_app.py:1-155]()

## Setup and Launch

The Gradio interface can be launched with a simple command after setting up the LatentSync environment:

```
python gradio_app.py
```

When executed, this command initializes the Gradio web app using `demo.launch(inbrowser=True, share=True)`, which automatically opens a web browser and creates a shareable public URL. The interface loads the default configuration from `configs/unet/stage2_512.yaml` and the model checkpoint from `checkpoints/latentsync_unet.pt`.

### Configuration Constants

The interface uses the following hardcoded paths defined at the module level:

| Constant | Value | Purpose |
|----------|-------|---------|
| `CONFIG_PATH` | `"configs/unet/stage2_512.yaml"` | Default UNet configuration |
| `CHECKPOINT_PATH` | `"checkpoints/latentsync_unet.pt"` | Default model checkpoint |

Sources: [gradio_app.py:8-9](), [gradio_app.py:154-155]()

## Interface Components

The Gradio interface is organized into a clean layout with input controls on the left and output display on the right:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        subgraph "Input Section"
            VideoInput["Video Upload"]
            AudioInput["Audio Upload"]
            ParamControls["Parameter Controls"]
            ProcessBtn["Process Button"]
        end
        
        subgraph "Output Section"
            VideoOutput["Output Video Display"]
            Examples["Example Files"]
        end
        
        subgraph "Parameter Controls"
            GuidanceScale["Guidance Scale Slider\n(1.0-3.0)"]
            InferenceSteps["Inference Steps Slider\n(10-50)"]
            Seed["Random Seed Input"]
        end
    end
    
    VideoInput --> ProcessBtn
    AudioInput --> ProcessBtn
    ParamControls --> ProcessBtn
    ProcessBtn --> VideoOutput
```

Sources: [gradio_app.py:89-147]()

### Input Components

The interface is built using `gr.Blocks()` and contains the following input components:

1. **Video Input**: `gr.Video(label="Input Video")` - Accepts uploaded video files that will serve as the base for lip syncing
2. **Audio Input**: `gr.Audio(label="Input Audio", type="filepath")` - Accepts uploaded audio files that contain the speech to sync with
3. **Parameter Controls**:
   - **Guidance Scale**: `gr.Slider(minimum=1.0, maximum=3.0, value=1.5, step=0.1)` - Controls the strength of audio guidance
   - **Inference Steps**: `gr.Slider(minimum=10, maximum=50, value=20, step=1)` - Controls the number of denoising steps
   - **Random Seed**: `gr.Number(value=1247, precision=0)` - Sets the random seed for reproducible results
4. **Process Button**: `gr.Button("Process Video")` - Initiates the lip-sync process

### Output Components

1. **Output Video**: `gr.Video(label="Output Video")` - Displays the resulting lip-synced video
2. **Examples**: `gr.Examples()` with pre-loaded demonstration files from the `assets/` directory

Sources: [gradio_app.py:112-141]()

## Using the Interface

### Step 1: Upload Input Files

Upload a video file to the "Input Video" section by either dragging and dropping a file or clicking to browse. Similarly, upload an audio file to the "Input Audio" section.

### Step 2: Configure Parameters

Adjust the following parameters according to your needs:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| Guidance Scale | 1.0-3.0 | 1.5 | A higher value improves lip-sync accuracy but may cause video distortion or jitter |
| Inference Steps | 10-50 | 20 | A higher value improves visual quality but slows down the generation speed |
| Random Seed | Any integer | 1247 | Controls the randomness of the generation process for reproducibility |

Sources: [gradio_app.py:116-126]()

### Step 3: Process the Video

Click the "Process Video" button to start the lip-sync process. The interface will show the processing status, and when complete, the output video will be displayed in the right panel.

### Step 4: View and Save Results

Once processing is complete, the output video will be displayed in the "Output Video" section. You can play the video directly in the browser and download it if needed.

## Examples

The interface includes pre-loaded examples that demonstrate the capabilities of LatentSync. These examples are defined in the `gr.Examples()` component and consist of pairs of video and audio files that can be quickly loaded to test the system:

```
assets/
|-- demo1_video.mp4 + demo1_audio.wav
|-- demo2_video.mp4 + demo2_audio.wav
|-- demo3_video.mp4 + demo3_audio.wav
```

The examples are configured as a 2D array where each row contains a video file path and corresponding audio file path, mapped to the `video_input` and `audio_input` components respectively.

Sources: [gradio_app.py:133-140]()

## Implementation Details

The Gradio interface serves as a frontend to the LatentSync pipeline. When a user initiates the processing, the following sequence of operations occurs:

### Process Flow

```mermaid
sequenceDiagram
    participant User
    participant GradioBlocks as "gr.Blocks"
    participant ProcessVideo as "process_video()"
    participant CreateArgs as "create_args()"
    participant MainInference as "scripts.inference.main()"
    participant LipsyncPipeline as "LipsyncPipeline"
    
    User->>GradioBlocks: Upload files & set parameters
    User->>GradioBlocks: Click process_btn
    GradioBlocks->>ProcessVideo: Call with inputs
    ProcessVideo->>CreateArgs: Prepare argparse.Namespace
    CreateArgs->>ProcessVideo: Return parsed args
    ProcessVideo->>MainInference: Call with config & args
    MainInference->>LipsyncPipeline: Initialize pipeline
    LipsyncPipeline->>MainInference: Return pipeline
    MainInference->>ProcessVideo: Return output path
    ProcessVideo->>GradioBlocks: Return output video
    GradioBlocks->>User: Display output video
```

### File Processing Workflow

```mermaid
flowchart TD
    subgraph "process_video() Function"
        CreateTempDir["Create ./temp directory"]
        NormalizePaths["Normalize video_path and audio_path"]
        GenerateOutputPath["Generate timestamped output path"]
        LoadConfig["Load OmegaConf from CONFIG_PATH"]
        UpdateConfig["Update config with user parameters"]
        CallCreateArgs["Call create_args()"]
        CallMainInference["Call scripts.inference.main()"]
    end
    
    subgraph "create_args() Function"
        CreateParser["Create argparse.ArgumentParser()"]
        AddArguments["Add required arguments"]
        ParseArgs["Parse args with hardcoded values"]
        ReturnNamespace["Return argparse.Namespace"]
    end
    
    CreateTempDir --> NormalizePaths
    NormalizePaths --> GenerateOutputPath
    GenerateOutputPath --> LoadConfig
    LoadConfig --> UpdateConfig
    UpdateConfig --> CallCreateArgs
    CallCreateArgs --> CreateParser
    CreateParser --> AddArguments
    AddArguments --> ParseArgs
    ParseArgs --> ReturnNamespace
    ReturnNamespace --> CallMainInference
```

Sources: [gradio_app.py:12-53](), [gradio_app.py:56-90](), [gradio_app.py:142-152]()

### Key Functions

1. **`process_video()`**: The main function that handles the video processing workflow. It:
   - Creates a temporary output directory using `Path("./temp")`
   - Normalizes file paths using `Path().absolute().as_posix()`
   - Creates a timestamped output filename using `datetime.now().strftime("%Y%m%d_%H%M%S")`
   - Loads UNet configuration using `OmegaConf.load(CONFIG_PATH)`
   - Updates configuration with user parameters for `guidance_scale` and `inference_steps`
   - Calls the main inference function from `scripts.inference.main()`
   - Returns the output path or raises `gr.Error()` on failure

2. **`create_args()`**: Prepares the command-line arguments required by the inference engine:
   - Creates an `argparse.ArgumentParser()` with all required arguments
   - Returns `argparse.Namespace` object with hardcoded values including:
     - `--inference_ckpt_path` set to `CHECKPOINT_PATH`
     - `--temp_dir` set to `"temp"`
     - `--enable_deepcache` flag automatically enabled

Sources: [gradio_app.py:12-53](), [gradio_app.py:56-90]()

## Troubleshooting

### Common Issues

1. **VRAM Limitations**: The interface requires approximately 7.8 GB of VRAM. If your GPU has less memory, you may encounter out-of-memory errors.
   
   Solution: Try reducing the inference steps or use the command-line interface with memory optimization options.

2. **Processing Errors**: If an error occurs during processing, the interface will display an error message.
   
   Solution: Check the console output for more detailed error information, and ensure that your input files are in supported formats.

3. **Slow Processing**: Processing time depends on the video length, resolution, and the number of inference steps.
   
   Solution: Reduce the number of inference steps for faster processing at the expense of some quality.

Sources: [gradio_app.py:51-53](), [README.md:106](), [tools/occupy_gpu.py:15-60]()

## Advanced Usage

For more advanced control over the LatentSync system, users can modify the configuration files directly or use the command-line interface. The Gradio interface uses the same underlying pipeline as the command-line interface but provides a more accessible entry point for most users.

Sources: [gradio_app.py:8-9](), [README.md:105-128]()

---

# Page: Cog Deployment

# Cog Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cog.yaml
- predict.py

</details>



This document covers the deployment of LatentSync using Cog, a containerized inference platform. The Cog deployment provides a standardized API interface for running LatentSync inference in production environments, handling model loading, weight downloading, and parameter validation automatically.

For information about other inference methods, see [Command Line Interface](#6.1) and [Gradio Web Interface](#6.2).

## Overview

The Cog deployment wraps the LatentSync inference pipeline in a containerized environment with automatic model downloading and setup. It exposes a clean API interface through the `Predictor` class that handles all the complexity of model initialization and inference execution.

### Cog Deployment Architecture

```mermaid
graph TB
    subgraph "Cog Container Environment"
        SETUP["setup()"] --> WEIGHTS_CHECK["Check MODEL_CACHE exists"]
        WEIGHTS_CHECK -->|"Not exists"| DOWNLOAD["download_weights()"]
        DOWNLOAD --> EXTRACT["Extract model.tar to checkpoints/"]
        EXTRACT --> SYMLINKS["Create auxiliary model symlinks"]
        WEIGHTS_CHECK -->|"Exists"| SYMLINKS
        SYMLINKS --> READY["Container Ready"]
    end
    
    subgraph "Inference API"
        READY --> PREDICT["predict()"]
        PREDICT --> VALIDATE["Validate input parameters"]
        VALIDATE --> SEED_GEN["Generate seed if needed"]
        SEED_GEN --> INFERENCE_CMD["Execute inference command"]
        INFERENCE_CMD --> OUTPUT["Return video output"]
    end
    
    subgraph "External Dependencies"
        MODEL_URL["MODEL_URL: weights.replicate.delivery"] --> DOWNLOAD
        PGET["pget download utility"] --> DOWNLOAD
        INFERENCE_SCRIPT["scripts.inference module"] --> INFERENCE_CMD
    end
    
    subgraph "Model Files"
        CHECKPOINTS["checkpoints/latentsync_unet.pt"] --> INFERENCE_CMD
        CONFIG["configs/unet/stage2.yaml"] --> INFERENCE_CMD
        AUXILIARY["checkpoints/auxiliary/vgg16-397923af.pth"] --> SYMLINKS
    end
```

Sources: [predict.py:1-58](), [cog.yaml:1-18]()

## Configuration

The Cog deployment is configured through `cog.yaml`, which defines the container environment and system requirements.

### Container Configuration

| Component | Configuration | Purpose |
|-----------|--------------|---------|
| **GPU Support** | `gpu: true, cuda: "12.1"` | Enables CUDA 12.1 for GPU acceleration |
| **Python Version** | `python_version: "3.10.13"` | Specifies Python runtime version |
| **System Packages** | `ffmpeg, libgl1` | Required for video processing and OpenGL |
| **Python Requirements** | `requirements.txt` | Installs all Python dependencies |
| **Download Utility** | `pget` binary | Fast parallel downloading tool |

### Build Process

```mermaid
graph LR
    BUILD_START["cog build"] --> INSTALL_SYSTEM["Install system packages"]
    INSTALL_SYSTEM --> INSTALL_PYTHON["Install Python dependencies"]
    INSTALL_PYTHON --> INSTALL_PGET["Download and install pget"]
    INSTALL_PGET --> CONTAINER_READY["Container Ready"]
    
    subgraph "System Dependencies"
        FFMPEG["ffmpeg"] --> INSTALL_SYSTEM
        LIBGL1["libgl1"] --> INSTALL_SYSTEM
    end
    
    subgraph "Python Dependencies"
        REQUIREMENTS["requirements.txt"] --> INSTALL_PYTHON
    end
```

Sources: [cog.yaml:4-15]()

## Predictor Implementation

The `Predictor` class in `predict.py` implements the Cog interface with two main methods: `setup()` for initialization and `predict()` for inference.

### Model Setup Process

The `setup()` method handles automatic model downloading and environment preparation:

```mermaid
graph TD
    SETUP_START["Predictor.setup()"] --> CHECK_CACHE["Check MODEL_CACHE exists"]
    CHECK_CACHE -->|"Missing"| DOWNLOAD_WEIGHTS["download_weights(MODEL_URL, MODEL_CACHE)"]
    DOWNLOAD_WEIGHTS --> PGET_EXTRACT["pget -xf model.tar checkpoints/"]
    PGET_EXTRACT --> CREATE_DIRS["mkdir -p ~/.cache/torch/hub/checkpoints"]
    CHECK_CACHE -->|"Exists"| CREATE_DIRS
    CREATE_DIRS --> SYMLINK_VGG["ln -s checkpoints/auxiliary/vgg16-397923af.pth"]
    SYMLINK_VGG --> SETUP_COMPLETE["Setup Complete"]
    
    subgraph "Constants"
        MODEL_CACHE_VAR["MODEL_CACHE = 'checkpoints'"] --> CHECK_CACHE
        MODEL_URL_VAR["MODEL_URL = 'https://weights.replicate.delivery/...'"] --> DOWNLOAD_WEIGHTS
    end
```

Sources: [predict.py:21-32]()

### Weight Download Implementation

The `download_weights()` function handles efficient model downloading with timing information:

| Step | Implementation | Purpose |
|------|----------------|---------|
| **Download Command** | `subprocess.check_call(["pget", "-xf", url, dest])` | Parallel download with extraction |
| **Progress Tracking** | `time.time()` measurements | Monitor download performance |
| **Error Handling** | `check_call()` with `close_fds=False` | Ensure download completion |

Sources: [predict.py:13-18]()

## Inference Process

The `predict()` method exposes the LatentSync inference pipeline through a clean API interface.

### Input Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `video` | `Path` | - | `None` | Input video file |
| `audio` | `Path` | - | `None` | Input audio file |
| `guidance_scale` | `float` | `1.0-3.0` | `2.0` | Diffusion guidance strength |
| `inference_steps` | `int` | `20-50` | `20` | Number of denoising steps |
| `seed` | `int` | `>0` | `0` | Random seed (0 for random) |

### Inference Execution Flow

```mermaid
graph TD
    PREDICT_START["predict()"] --> SEED_HANDLE["Handle seed parameter"]
    SEED_HANDLE -->|"seed <= 0"| RANDOM_SEED["seed = int.from_bytes(os.urandom(2), 'big')"]
    SEED_HANDLE -->|"seed > 0"| USE_SEED["Use provided seed"]
    RANDOM_SEED --> PREPARE_PATHS["Prepare file paths"]
    USE_SEED --> PREPARE_PATHS
    
    PREPARE_PATHS --> SET_PATHS["video_path, audio_path, config_path, ckpt_path"]
    SET_PATHS --> BUILD_COMMAND["Build inference command string"]
    BUILD_COMMAND --> EXECUTE["os.system(inference_command)"]
    EXECUTE --> RETURN_OUTPUT["Return Path(output_path)"]
    
    subgraph "File Paths"
        CONFIG_PATH["configs/unet/stage2.yaml"] --> SET_PATHS
        CKPT_PATH["checkpoints/latentsync_unet.pt"] --> SET_PATHS
        OUTPUT_PATH["/tmp/video_out.mp4"] --> SET_PATHS
    end
    
    subgraph "Inference Command"
        PYTHON_MODULE["python -m scripts.inference"] --> BUILD_COMMAND
        UNET_CONFIG["--unet_config_path"] --> BUILD_COMMAND
        INFERENCE_CKPT["--inference_ckpt_path"] --> BUILD_COMMAND
        GUIDANCE_SCALE["--guidance_scale"] --> BUILD_COMMAND
        VIDEO_PATH["--video_path"] --> BUILD_COMMAND
        AUDIO_PATH["--audio_path"] --> BUILD_COMMAND
        VIDEO_OUT["--video_out_path"] --> BUILD_COMMAND
        SEED_PARAM["--seed"] --> BUILD_COMMAND
        INFERENCE_STEPS["--inference_steps"] --> BUILD_COMMAND
    end
```

Sources: [predict.py:34-57]()

## Command Construction

The `predict()` method constructs and executes the inference command by calling the main inference script with all necessary parameters:

```bash
python -m scripts.inference \
    --unet_config_path configs/unet/stage2.yaml \
    --inference_ckpt_path checkpoints/latentsync_unet.pt \
    --guidance_scale 2.0 \
    --video_path input.mp4 \
    --audio_path input.wav \
    --video_out_path /tmp/video_out.mp4 \
    --seed 12345 \
    --inference_steps 20
```

This approach maintains consistency with the command-line interface while providing the containerized deployment benefits of Cog.

Sources: [predict.py:54-56]()

## Deployment Process

To deploy LatentSync using Cog:

1. **Build the container**: `cog build` creates the containerized environment
2. **Push to registry**: `cog push` uploads the container to a registry
3. **Deploy**: Platform-specific deployment commands expose the API endpoint

The Cog deployment automatically handles:
- Model weight downloading on first run
- Environment setup and dependency management
- Input validation and parameter checking
- Output file management and cleanup

Sources: [predict.py:1-58](), [cog.yaml:1-18]()

---

# Page: Image Processing Subsystem

# Image Processing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- latentsync/utils/affine_transform.py
- latentsync/utils/image_processor.py

</details>



## Purpose and Scope

The Image Processing Subsystem handles the preprocessing of input images and videos for the LatentSync pipeline. This subsystem is responsible for face detection, alignment, affine transformations, masking, and video frame processing. It serves as the critical first stage in the inference pipeline, preparing visual data for the diffusion model.

For information about the core inference pipeline that consumes the output of this subsystem, see [Core Components](#2.1). For training-related image processing, see [Data Preprocessing Pipeline](#4).

## Architecture Overview

The subsystem consists of three main components that work together to transform raw images and videos into the format required by the LatentSync diffusion model:

```mermaid
graph TB
    subgraph "Input Sources"
        RAW_IMAGE["Raw Image/Video Frame"]
        RAW_VIDEO["Raw Video File"]
    end
    
    subgraph "Core Processing Components"
        FACE_DETECTOR["FaceDetector"]
        ALIGN_RESTORE["AlignRestore"]
        IMAGE_PROCESSOR["ImageProcessor"]
        VIDEO_PROCESSOR["VideoProcessor"]
    end
    
    subgraph "Processing Operations"
        FACE_DETECTION["Face Detection & Landmark Extraction"]
        AFFINE_TRANSFORM["Affine Transformation"]
        MASK_APPLICATION["Mask Application"]
        NORMALIZATION["Normalization & Resizing"]
    end
    
    subgraph "Outputs"
        PROCESSED_IMAGE["Processed Image Tensor"]
        MASKED_IMAGE["Masked Image Tensor"]
        MASK_TENSOR["Mask Tensor"]
        AFFINE_MATRIX["Affine Matrix"]
    end
    
    RAW_IMAGE --> IMAGE_PROCESSOR
    RAW_VIDEO --> VIDEO_PROCESSOR
    
    IMAGE_PROCESSOR --> FACE_DETECTOR
    IMAGE_PROCESSOR --> ALIGN_RESTORE
    VIDEO_PROCESSOR --> IMAGE_PROCESSOR
    
    FACE_DETECTOR --> FACE_DETECTION
    ALIGN_RESTORE --> AFFINE_TRANSFORM
    IMAGE_PROCESSOR --> MASK_APPLICATION
    IMAGE_PROCESSOR --> NORMALIZATION
    
    FACE_DETECTION --> AFFINE_TRANSFORM
    AFFINE_TRANSFORM --> PROCESSED_IMAGE
    MASK_APPLICATION --> MASKED_IMAGE
    MASK_APPLICATION --> MASK_TENSOR
    AFFINE_TRANSFORM --> AFFINE_MATRIX
    NORMALIZATION --> PROCESSED_IMAGE
```

**Sources:** [latentsync/utils/image_processor.py:1-123](), [latentsync/utils/affine_transform.py:1-146]()

## Core Components

### AlignRestore Class

The `AlignRestore` class handles face alignment and restoration using affine transformations. It is initialized with specific parameters for face template alignment and supports both alignment and restoration operations.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `align_points` | int | 3 | Number of landmark points for alignment |
| `resolution` | int | 256 | Target resolution for face alignment |
| `device` | str | "cpu" | Device for tensor operations |
| `dtype` | torch.dtype | torch.float16 | Data type for computations |

The class maintains a face template with predefined landmark positions and scaling ratios based on the target resolution.

```mermaid
graph TB
    subgraph "AlignRestore Components"
        FACE_TEMPLATE["face_template<br/>np.array[[19-2, 30-10], [56+2, 30-10], [37.5, 45-5]]"]
        CROP_RATIO["crop_ratio<br/>resolution/256 * 2.8"]
        FACE_SIZE["face_size<br/>(75*ratio, 100*ratio)"]
        FILL_VALUE["fill_value<br/>[127, 127, 127]"]
    end
    
    subgraph "Main Operations"
        ALIGN_WARP["align_warp_face()"]
        RESTORE_IMG["restore_img()"]
        TRANSFORM_POINTS["transformation_from_points()"]
    end
    
    subgraph "Tensor Operations"
        KORNIA_WARP["kornia.geometry.transform.warp_affine()"]
        KORNIA_INVERT["kornia.geometry.transform.invert_affine_transform()"]
        KORNIA_EROSION["kornia.morphology.erosion()"]
        KORNIA_BLUR["kornia.filters.gaussian_blur2d()"]
    end
    
    FACE_TEMPLATE --> TRANSFORM_POINTS
    CROP_RATIO --> FACE_SIZE
    FACE_SIZE --> ALIGN_WARP
    FILL_VALUE --> KORNIA_WARP
    
    ALIGN_WARP --> KORNIA_WARP
    RESTORE_IMG --> KORNIA_INVERT
    RESTORE_IMG --> KORNIA_EROSION
    RESTORE_IMG --> KORNIA_BLUR
    TRANSFORM_POINTS --> ALIGN_WARP
```

**Sources:** [latentsync/utils/affine_transform.py:10-24](), [latentsync/utils/affine_transform.py:25-42](), [latentsync/utils/affine_transform.py:44-96]()

### ImageProcessor Class

The `ImageProcessor` class provides high-level image processing functionality, combining face detection, alignment, masking, and normalization operations.

| Method | Purpose | Input | Output |
|--------|---------|-------|--------|
| `affine_transform()` | Align face to template | Image tensor | Aligned face, box, affine matrix |
| `preprocess_fixed_mask_image()` | Apply fixed mask | Image tensor | Pixel values, masked values, mask |
| `prepare_masks_and_masked_images()` | Batch process images | Image batch | Processed batch tensors |
| `process_images()` | Basic image processing | Image batch | Normalized pixel values |

**Sources:** [latentsync/utils/image_processor.py:34-101]()

### VideoProcessor Class

The `VideoProcessor` class extends image processing capabilities to handle video sequences, processing each frame individually while maintaining temporal consistency.

**Sources:** [latentsync/utils/image_processor.py:103-117]()

## Face Alignment and Transformation Process

The face alignment process uses a three-point landmark system to align faces to a predefined template, ensuring consistent face positioning across all processed images.

```mermaid
graph TB
    subgraph "Landmark Detection"
        INPUT_IMAGE["Input Image"]
        FACE_DETECTOR["FaceDetector.detect()"]
        LANDMARK_106["106 Facial Landmarks"]
    end
    
    subgraph "Key Point Extraction"
        LEFT_EYE["Left Eye Center<br/>landmarks[43,48,49,51,50]"]
        RIGHT_EYE["Right Eye Center<br/>landmarks[101:106]"]
        NOSE_CENTER["Nose Center<br/>landmarks[74,77,83,86]"]
    end
    
    subgraph "Affine Transformation"
        LANDMARKS_3["3 Key Points"]
        FACE_TEMPLATE["Face Template"]
        AFFINE_MATRIX["Affine Matrix Calculation"]
        KORNIA_WARP["kornia.warp_affine()"]
    end
    
    subgraph "Output"
        ALIGNED_FACE["Aligned Face"]
        BOUNDING_BOX["Bounding Box"]
        TRANSFORM_MATRIX["Transform Matrix"]
    end
    
    INPUT_IMAGE --> FACE_DETECTOR
    FACE_DETECTOR --> LANDMARK_106
    
    LANDMARK_106 --> LEFT_EYE
    LANDMARK_106 --> RIGHT_EYE
    LANDMARK_106 --> NOSE_CENTER
    
    LEFT_EYE --> LANDMARKS_3
    RIGHT_EYE --> LANDMARKS_3
    NOSE_CENTER --> LANDMARKS_3
    
    LANDMARKS_3 --> AFFINE_MATRIX
    FACE_TEMPLATE --> AFFINE_MATRIX
    AFFINE_MATRIX --> KORNIA_WARP
    
    KORNIA_WARP --> ALIGNED_FACE
    KORNIA_WARP --> BOUNDING_BOX
    AFFINE_MATRIX --> TRANSFORM_MATRIX
```

**Sources:** [latentsync/utils/image_processor.py:54-71](), [latentsync/utils/affine_transform.py:25-42](), [latentsync/utils/affine_transform.py:98-145]()

## Mask Processing

The subsystem uses a fixed mask image to define the lip region for processing. The mask is loaded once and applied consistently across all images.

### Fixed Mask Loading

The `load_fixed_mask()` function loads a predefined mask image and resizes it to match the target resolution:

```mermaid
graph LR
    subgraph "Mask Loading Process"
        MASK_FILE["mask.png<br/>latentsync/utils/mask.png"]
        CV2_LOAD["cv2.imread()"]
        COLOR_CONVERT["cv2.cvtColor(BGR2RGB)"]
        RESIZE["cv2.resize(resolution x resolution)"]
        NORMALIZE["/ 255.0"]
        REARRANGE["rearrange(h w c -> c h w)"]
        MASK_TENSOR["Mask Tensor"]
    end
    
    MASK_FILE --> CV2_LOAD
    CV2_LOAD --> COLOR_CONVERT
    COLOR_CONVERT --> RESIZE
    RESIZE --> NORMALIZE
    NORMALIZE --> REARRANGE
    REARRANGE --> MASK_TENSOR
```

**Sources:** [latentsync/utils/image_processor.py:26-31]()

### Mask Application

The mask is applied during preprocessing to create masked images that focus processing on the lip region:

| Processing Step | Operation | Formula |
|----------------|-----------|---------|
| Normalization | Convert to [-1, 1] range | `(pixel_values - 0.5) / 0.5` |
| Mask Application | Element-wise multiplication | `masked_values = pixel_values * mask_image` |
| Mask Extraction | Single channel | `mask = mask_image[0:1]` |

**Sources:** [latentsync/utils/image_processor.py:73-80]()

## Face Restoration Process

The restoration process reverses the affine transformation to place the processed face back into the original image context with proper blending.

```mermaid
graph TB
    subgraph "Restoration Inputs"
        ORIGINAL_IMG["Original Image"]
        PROCESSED_FACE["Processed Face"]
        AFFINE_MATRIX["Affine Matrix"]
    end
    
    subgraph "Inverse Transformation"
        INVERT_AFFINE["kornia.invert_affine_transform()"]
        WARP_FACE["kornia.warp_affine()"]
        WARP_MASK["kornia.warp_affine()"]
    end
    
    subgraph "Blending Operations"
        MASK_EROSION["kornia.morphology.erosion()"]
        GAUSSIAN_BLUR["kornia.filters.gaussian_blur2d()"]
        SOFT_BLEND["Soft Mask Blending"]
    end
    
    subgraph "Output"
        RESTORED_IMAGE["Restored Image"]
    end
    
    AFFINE_MATRIX --> INVERT_AFFINE
    PROCESSED_FACE --> WARP_FACE
    INVERT_AFFINE --> WARP_FACE
    INVERT_AFFINE --> WARP_MASK
    
    WARP_MASK --> MASK_EROSION
    MASK_EROSION --> GAUSSIAN_BLUR
    GAUSSIAN_BLUR --> SOFT_BLEND
    
    WARP_FACE --> SOFT_BLEND
    ORIGINAL_IMG --> SOFT_BLEND
    SOFT_BLEND --> RESTORED_IMAGE
```

**Sources:** [latentsync/utils/affine_transform.py:44-96]()

## Configuration and Usage

### Initialization Parameters

The subsystem components can be configured for different resolutions and devices:

```python
# ImageProcessor initialization
image_processor = ImageProcessor(
    resolution=512,        # Target resolution
    device="cuda",         # Processing device
    mask_image=None       # Optional custom mask
)

# VideoProcessor initialization  
video_processor = VideoProcessor(
    resolution=512,        # Target resolution
    device="cuda"         # Processing device
)
```

### Processing Pipeline Integration

The image processing subsystem integrates with the main inference pipeline through standardized tensor outputs:

| Output Tensor | Shape | Data Type | Range | Purpose |
|---------------|-------|-----------|--------|---------|
| `pixel_values` | (B, C, H, W) | float32 | [-1, 1] | Normalized images |
| `masked_pixel_values` | (B, C, H, W) | float32 | [-1, 1] | Masked lip region |
| `masks` | (B, 1, H, W) | float32 | [0, 1] | Binary masks |
| `affine_matrix` | (B, 2, 3) | float32 | - | Transformation matrices |

**Sources:** [latentsync/utils/image_processor.py:82-91](), [latentsync/utils/image_processor.py:93-100]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- configs/syncnet/syncnet_16_pixel.yaml
- configs/unet/stage1.yaml
- configs/unet/stage1_512.yaml
- configs/unet/stage2.yaml
- configs/unet/stage2_512.yaml
- configs/unet/stage2_efficient.yaml

</details>



This page provides a comprehensive reference for all configuration options used in the LatentSync system. It covers configuration parameters for the UNet and SyncNet models, which are central to the lip synchronization process. For information about training workflows, see [Training](#5), and for inference setup, see [Inference](#6).

## Configuration System Overview

LatentSync uses YAML configuration files to define model architectures, training parameters, and data processing settings. These configuration files are organized by model type and training stage.

```mermaid
flowchart TD
    subgraph "Configuration Files"
        UNetConfigs["UNet Configurations"]
        SyncNetConfigs["SyncNet Configurations"]
    end
    
    subgraph "UNet Configurations"
        Stage1["stage1.yaml"]
        Stage2["stage2.yaml"]
        Stage2Efficient["stage2_efficient.yaml"]
    end
    
    subgraph "SyncNet Configurations"
        SyncNet16Pixel["syncnet_16_pixel.yaml"]
        SyncNet16PixelAttn["syncnet_16_pixel_attn.yaml"]
    end
    
    UNetConfigs --> Stage1
    UNetConfigs --> Stage2
    UNetConfigs --> Stage2Efficient
    
    SyncNetConfigs --> SyncNet16Pixel
    SyncNetConfigs --> SyncNet16PixelAttn
    
    Stage1 --> UNet3DModel["UNet3DConditionModel"]
    Stage2 --> UNet3DModel
    Stage2Efficient --> UNet3DModel
    
    SyncNet16Pixel --> SyncNetModel["SyncNet Model"]
    SyncNet16PixelAttn --> SyncNetModel
    
    UNet3DModel --> Pipeline["LipsyncPipeline"]
    SyncNetModel --> Pipeline
```

Sources: [configs/unet/stage1.yaml](), [configs/unet/stage2.yaml](), [configs/unet/stage2_efficient.yaml](), [configs/syncnet/syncnet_16_pixel.yaml](), [configs/syncnet/syncnet_16_pixel_attn.yaml]()

## UNet Configuration

The UNet configuration files control the architecture and training parameters for the UNet3DConditionModel, which is responsible for generating synchronized lip movements.

### Configuration Structure

```mermaid
flowchart TD
    UNetConfig["UNet Configuration"]
    
    subgraph "Main Sections"
        DataConfig["data section"]
        CkptConfig["ckpt section"]
        RunConfig["run section"]
        OptimizerConfig["optimizer section"]
        ModelConfig["model section"]
    end
    
    UNetConfig --> DataConfig
    UNetConfig --> CkptConfig
    UNetConfig --> RunConfig
    UNetConfig --> OptimizerConfig
    UNetConfig --> ModelConfig
    
    DataConfig --> DataSettings["Data paths, batch sizes,\naudio settings"]
    CkptConfig --> CheckpointSettings["Resume paths,\nsave intervals"]
    RunConfig --> TrainingSettings["Loss weights,\ninference steps,\ntraining parameters"]
    OptimizerConfig --> OptimizationSettings["Learning rates,\nschedulers"]
    ModelConfig --> ArchitectureSettings["Network architecture,\nmotion module settings"]
```

Sources: [configs/unet/stage1.yaml](), [configs/unet/stage2.yaml](), [configs/unet/stage2_efficient.yaml]()

### Data Configuration

The `data` section defines paths, data sources, and preprocessing parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `syncnet_config_path` | string | Path to SyncNet configuration file |
| `train_output_dir` | string | Directory to save training outputs |
| `train_fileslist` | string | Path to file containing training data list |
| `train_data_dir` | string | Base directory for training data |
| `audio_embeds_cache_dir` | string | Directory for cached audio embeddings |
| `audio_mel_cache_dir` | string | Directory for cached audio melspectrograms |
| `val_video_path` | string | Path to validation video |
| `val_audio_path` | string | Path to validation audio |
| `batch_size` | integer | Batch size for training |
| `num_workers` | integer | Number of data loading workers |
| `num_frames` | integer | Number of frames per sequence |
| `resolution` | integer | Image resolution (pixels) |
| `mask_image_path` | string | Path to mask image for face regions |
| `audio_sample_rate` | integer | Audio sampling rate in Hz |
| `video_fps` | integer | Video frames per second |
| `audio_feat_length` | list[integer] | Length of audio features [before, after] |

Sources: [configs/unet/stage1.yaml:1-18]()

### Checkpoint Configuration

The `ckpt` section defines checkpoint loading and saving behavior:

| Parameter | Type | Description |
|-----------|------|-------------|
| `resume_ckpt_path` | string | Path to checkpoint for resuming training |
| `save_ckpt_steps` | integer | Save checkpoint every N steps |

Sources: [configs/unet/stage1.yaml:20-22]()

### Run Configuration

The `run` section controls training execution and loss function weights:

| Parameter | Type | Description |
|-----------|------|-------------|
| `pixel_space_supervise` | boolean | Whether to supervise in pixel space (vs. latent space) |
| `use_syncnet` | boolean | Whether to use SyncNet for sync loss |
| `sync_loss_weight` | float | Weight for synchronization loss |
| `perceptual_loss_weight` | float | Weight for perceptual loss |
| `recon_loss_weight` | float | Weight for reconstruction loss |
| `guidance_scale` | float | Classifier-free guidance scale |
| `trepa_loss_weight` | float | Weight for TREPA loss (temporal coherence) |
| `inference_steps` | integer | Number of inference steps |
| `trainable_modules` | list[string] | Module names to train (in stage2+) |
| `seed` | integer | Random seed |
| `use_mixed_noise` | boolean | Whether to use mixed noise schedule |
| `mixed_noise_alpha` | float | Alpha parameter for mixed noise |
| `mixed_precision_training` | boolean | Whether to use mixed precision training |
| `enable_gradient_checkpointing` | boolean | Whether to use gradient checkpointing |
| `max_train_steps` | integer | Maximum number of training steps |
| `max_train_epochs` | integer | Maximum number of training epochs (-1 for no limit) |

Sources: [configs/unet/stage1.yaml:24-39](), [configs/unet/stage2.yaml:24-42](), [configs/unet/stage2_efficient.yaml:24-42]()

### Optimizer Configuration

The `optimizer` section controls optimization parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `lr` | float | Learning rate |
| `scale_lr` | boolean | Whether to scale learning rate based on batch size |
| `max_grad_norm` | float | Maximum gradient norm for clipping |
| `lr_scheduler` | string | Learning rate scheduler type |
| `lr_warmup_steps` | integer | Number of warmup steps for learning rate |

Sources: [configs/unet/stage1.yaml:41-46]()

### Model Configuration

The `model` section defines the UNet architecture and its components:

| Parameter | Type | Description |
|-----------|------|-------------|
| `act_fn` | string | Activation function |
| `add_audio_layer` | boolean | Whether to add audio processing layers |
| `attention_head_dim` | integer | Dimension of attention heads |
| `block_out_channels` | list[integer] | Output channels for each block |
| `center_input_sample` | boolean | Whether to center input samples |
| `cross_attention_dim` | integer | Dimension for cross-attention |
| `down_block_types` | list[string] | Types of downsampling blocks |
| `mid_block_type` | string | Type of middle block |
| `up_block_types` | list[string] | Types of upsampling blocks |
| `downsample_padding` | integer | Padding for downsampling |
| `flip_sin_to_cos` | boolean | Whether to flip sin to cos in positional encoding |
| `freq_shift` | integer | Frequency shift for positional encoding |
| `in_channels` | integer | Number of input channels |
| `layers_per_block` | integer | Number of layers per block |
| `mid_block_scale_factor` | float | Scale factor for middle block |
| `norm_eps` | float | Epsilon for normalization layers |
| `norm_num_groups` | integer | Number of groups for group normalization |
| `out_channels` | integer | Number of output channels |
| `sample_size` | integer | Sample size for processing |
| `resnet_time_scale_shift` | string | Type of time scale shift in ResNet |
| `use_motion_module` | boolean | Whether to use motion module |
| `motion_module_resolutions` | list[integer] | Resolutions for motion module |
| `motion_module_mid_block` | boolean | Whether to add motion module to middle block |
| `motion_module_decoder_only` | boolean | Whether to add motion module only to decoder |
| `motion_module_type` | string | Type of motion module |
| `motion_module_kwargs` | object | Additional parameters for motion module |

Sources: [configs/unet/stage1.yaml:48-97](), [configs/unet/stage2.yaml:51-99](), [configs/unet/stage2_efficient.yaml:51-99](), [latentsync/models/unet.py:42-97]()

### Motion Module Configuration

The motion module is configured as part of the model section with these parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_attention_heads` | integer | Number of attention heads in motion module |
| `num_transformer_block` | integer | Number of transformer blocks |
| `attention_block_types` | list[string] | Types of attention blocks |
| `temporal_position_encoding` | boolean | Whether to use temporal position encoding |
| `temporal_position_encoding_max_len` | integer | Maximum length for temporal position encoding |
| `temporal_attention_dim_div` | integer | Divisor for temporal attention dimension |
| `zero_initialize` | boolean | Whether to initialize with zeros |

Sources: [configs/unet/stage1.yaml:87-97](), [configs/unet/stage2.yaml:90-99](), [configs/unet/stage2_efficient.yaml:90-99]()

### Stage-Specific Configuration Differences

Here are the key differences between the UNet configuration stages:

#### Stage 1 (256x256 and 512x512)
- Basic latent diffusion training
- `pixel_space_supervise: false`
- `use_syncnet: false`
- `use_motion_module: false`
- Available in both 256x256 and 512x512 resolutions

#### Stage 2 (256x256 and 512x512)
- Pixel-space supervision
- SyncNet-guided training
- Motion module enabled
- Trainable modules specified
- Full motion module in both encoder and decoder
- Available in both 256x256 and 512x512 resolutions

#### Stage 2 Efficient (256x256 only)
- Similar to Stage 2
- `trepa_loss_weight: 0` (no temporal regularization)
- `motion_module_decoder_only: true` (motion module only in decoder)
- Reduced trainable modules: `["motion_modules.", "attn2."]`

### Resolution-Specific Configurations

LatentSync provides both 256x256 and 512x512 resolution configurations:

| Configuration | Resolution | Sample Size | Typical Use Case |
|---------------|------------|-------------|------------------|
| `stage1.yaml` | 256x256 | 64x64 | Initial training, faster iteration |
| `stage1_512.yaml` | 512x512 | 128x128 | High-resolution initial training |
| `stage2.yaml` | 256x256 | 64x64 | Standard quality training |
| `stage2_512.yaml` | 512x512 | 128x128 | High-resolution training |
| `stage2_efficient.yaml` | 256x256 | 64x64 | Efficient training/inference |

The 512x512 configurations have identical parameters to their 256x256 counterparts except for the `resolution` parameter, which affects the VAE latent space dimensions.

Sources: [configs/unet/stage1.yaml:25-27](), [configs/unet/stage2.yaml:25-27](), [configs/unet/stage2_efficient.yaml:25-27](), [configs/unet/stage1.yaml:85](), [configs/unet/stage2.yaml:85-88](), [configs/unet/stage2_efficient.yaml:85-88](), [configs/unet/stage1_512.yaml:14](), [configs/unet/stage2_512.yaml:14](), [configs/unet/stage2_efficient.yaml:34-35]()

## SyncNet Configuration

SyncNet is used for measuring and improving audio-visual synchronization. Its configuration controls the audio-visual encoding architecture and training process.

### Configuration Structure

```mermaid
flowchart TD
    SyncNetConfig["SyncNet Configuration"]
    
    subgraph "Main Sections"
        ModelConfig["model section"]
        CkptConfig["ckpt section"]
        DataConfig["data section"]
        OptimizerConfig["optimizer section"]
        RunConfig["run section"]
    end
    
    SyncNetConfig --> ModelConfig
    SyncNetConfig --> CkptConfig
    SyncNetConfig --> DataConfig
    SyncNetConfig --> OptimizerConfig
    SyncNetConfig --> RunConfig
    
    ModelConfig --> EncoderSettings["Audio and visual\nencoder architectures"]
    CkptConfig --> CheckpointSettings["Checkpoint paths,\nsave intervals"]
    DataConfig --> DataSettings["Data paths,\nbatch sizes,\nprocessing settings"]
    OptimizerConfig --> OptimizationSettings["Learning rate,\ngradient norms"]
    RunConfig --> TrainingSettings["Training steps,\nvalidation frequency,\nprecision settings"]
```

Sources: [configs/syncnet/syncnet_16_pixel.yaml](), [configs/syncnet/syncnet_16_pixel_attn.yaml]()

### Model Configuration

The `model` section defines the audio and visual encoders:

#### Audio Encoder

| Parameter | Type | Description |
|-----------|------|-------------|
| `in_channels` | integer | Number of input channels (1 for audio) |
| `block_out_channels` | list[integer] | Output channels for each block |
| `downsample_factors` | list[union[integer, list]] | Downsampling factors for each block |
| `attn_blocks` | list[integer] | Number of attention blocks per layer |
| `dropout` | float | Dropout probability |

#### Visual Encoder

| Parameter | Type | Description |
|-----------|------|-------------|
| `in_channels` | integer | Number of input channels (48 for video) |
| `block_out_channels` | list[integer] | Output channels for each block |
| `downsample_factors` | list[union[integer, list]] | Downsampling factors for each block |
| `attn_blocks` | list[integer] | Number of attention blocks per layer |
| `dropout` | float | Dropout probability |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:1-14](), [configs/syncnet/syncnet_16_pixel_attn.yaml:1-14]()

### Checkpoint Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `resume_ckpt_path` | string | Path to checkpoint for resuming training |
| `inference_ckpt_path` | string | Path to checkpoint for inference |
| `save_ckpt_steps` | integer | Save checkpoint every N steps |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:16-18](), [configs/syncnet/syncnet_16_pixel_attn.yaml:16-18]()

### Data Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `train_output_dir` | string | Directory to save training outputs |
| `num_val_samples` | integer | Number of validation samples |
| `batch_size` | integer | Batch size for training |
| `num_workers` | integer | Number of data loading workers |
| `latent_space` | boolean | Whether to operate in latent space |
| `num_frames` | integer | Number of frames per sequence |
| `resolution` | integer | Image resolution (pixels) |
| `train_fileslist` | string | Path to file containing training data list |
| `train_data_dir` | string | Base directory for training data |
| `val_fileslist` | string | Path to file containing validation data list |
| `val_data_dir` | string | Base directory for validation data |
| `audio_mel_cache_dir` | string | Directory for cached audio melspectrograms |
| `lower_half` | boolean | Whether to use only lower half of face |
| `audio_sample_rate` | integer | Audio sampling rate in Hz |
| `video_fps` | integer | Video frames per second |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:20-35](), [configs/syncnet/syncnet_16_pixel_attn.yaml:20-35]()

### Optimizer Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `lr` | float | Learning rate |
| `max_grad_norm` | float | Maximum gradient norm for clipping |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:37-39](), [configs/syncnet/syncnet_16_pixel_attn.yaml:37-39]()

### Run Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_train_steps` | integer | Maximum number of training steps |
| `validation_steps` | integer | Frequency of validation |
| `mixed_precision_training` | boolean | Whether to use mixed precision training |
| `seed` | integer | Random seed |

Sources: [configs/syncnet/syncnet_16_pixel.yaml:41-45](), [configs/syncnet/syncnet_16_pixel_attn.yaml:41-45]()

### SyncNet Variants

There are two main SyncNet configuration variants:

1. **syncnet_16_pixel.yaml**: Basic SyncNet without attention
2. **syncnet_16_pixel_attn.yaml**: SyncNet with attention in intermediate layers

The key difference is in the `attn_blocks` parameter within both encoders, where `syncnet_16_pixel_attn.yaml` adds attention blocks to certain layers:

```diff
Audio Encoder:
- attn_blocks: [0, 0, 0, 0, 0, 0, 0]
+ attn_blocks: [0, 0, 0, 1, 1, 0, 0]

Visual Encoder:
- attn_blocks: [0, 0, 0, 0, 0, 0, 0, 0]
+ attn_blocks: [0, 0, 0, 0, 1, 1, 0, 0]
```

The attention-enabled variant (`syncnet_16_pixel_attn.yaml`) is commonly used in Stage 2+ training configurations, as referenced in the UNet configuration files via the `syncnet_config_path` parameter.

Sources: [configs/syncnet/syncnet_16_pixel.yaml:6,12](), [configs/syncnet/syncnet_16_pixel_attn.yaml:6,12]()

## Audio Feature Extraction Configuration

LatentSync uses Whisper for audio feature extraction. The Whisper model can be configured by selecting different model sizes:

| Model Name | Description |
|------------|-------------|
| `tiny.en` | Tiny model, English-only |
| `tiny` | Tiny model, multilingual |
| `base.en` | Base model, English-only |
| `base` | Base model, multilingual |
| `small.en` | Small model, English-only |
| `small` | Small model, multilingual |
| `medium.en` | Medium model, English-only |
| `medium` | Medium model, multilingual |
| `large` | Large model, multilingual |
| `large-v1` | Large model v1, multilingual |
| `large-v2` | Large model v2, multilingual |
| `large-v3` | Large model v3, multilingual |

Sources: [latentsync/whisper/whisper/__init__.py:17-30]()

The model can be loaded with the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Model name or path to checkpoint |
| `device` | string/torch.device | Device to load model on |
| `download_root` | string | Path to download directory |
| `in_memory` | boolean | Whether to preload model in memory |

Sources: [latentsync/whisper/whisper/__init__.py:75-97]()

## Configuration Loading and Usage in Code

### Configuration Loading Pipeline

```mermaid
flowchart TD
    subgraph "Training Scripts"
        train_unet["scripts/train_unet.py"]
        train_syncnet["scripts/train_syncnet.py"]
    end
    
    subgraph "Configuration Files"
        unet_configs["configs/unet/*.yaml"]
        syncnet_configs["configs/syncnet/*.yaml"]
    end
    
    subgraph "Configuration Parsers"
        omegaconf["OmegaConf.load()"]
        config_dict["Configuration Dictionary"]
    end
    
    subgraph "Model Instantiation"
        unet_model["UNet3DConditionModel.from_config()"]
        syncnet_model["SyncNet Model"]
        motion_modules["Motion Module Components"]
        audio_encoder["Audio2Feature (Whisper)"]
    end
    
    train_unet -->|"loads config"| unet_configs
    train_syncnet -->|"loads config"| syncnet_configs
    unet_configs --> omegaconf
    syncnet_configs --> omegaconf
    omegaconf --> config_dict
    
    config_dict -->|"model section"| unet_model
    config_dict -->|"syncnet_config_path"| syncnet_model
    config_dict -->|"motion_module_*"| motion_modules
    config_dict -->|"cross_attention_dim"| audio_encoder
    
    unet_model --> motion_modules
    syncnet_model -->|"sync loss"| unet_model
    audio_encoder -->|"audio features"| unet_model
```

### Code Entity Mapping

The following table shows how configuration parameters map to specific code entities:

| Configuration Section | Code Entity | File Location |
|----------------------|-------------|---------------|
| `model.block_out_channels` | `UNet3DConditionModel.__init__()` | `latentsync/models/unet.py` |
| `model.cross_attention_dim` | `Audio2Feature` constructor | `latentsync/audio/audio2feature.py` |
| `model.motion_module_*` | `get_motion_module()` | `latentsync/models/motion_module.py` |
| `data.batch_size` | `DataLoader` initialization | `scripts/train_unet.py` |
| `optimizer.lr` | `torch.optim.AdamW` | `scripts/train_unet.py` |
| `run.inference_steps` | `DDIMScheduler.set_timesteps()` | `latentsync/pipelines/lipsync_pipeline.py` |

### Configuration Integration Points

```mermaid
flowchart LR
    subgraph "Training"
        train_script["scripts/train_unet.py"]
        config_load["config = OmegaConf.load(args.config)"]
        model_init["UNet3DConditionModel.from_config()"]
        optimizer_init["AdamW(params, lr=config.optimizer.lr)"]
    end
    
    subgraph "Inference"
        inference_script["scripts/inference.py"]
        pipeline_init["LipsyncPipeline()"]
        scheduler_init["DDIMScheduler()"]
    end
    
    train_script --> config_load
    config_load --> model_init
    config_load --> optimizer_init
    
    inference_script --> pipeline_init
    pipeline_init --> scheduler_init
```

Sources: [scripts/train_unet.py:1-50](), [scripts/train_syncnet.py:1-50](), [latentsync/models/unet.py:39-472](), [latentsync/pipelines/lipsync_pipeline.py:1-100](), [latentsync/audio/audio2feature.py:1-50]()

## Best Practices for Configuration

1. **Stage-based Training**: Use staged training with progressively more advanced configurations:
   - Start with Stage 1 for initial latent space training
   - Progress to Stage 2 for pixel-space supervision with full motion module
   - Use Stage 2 Efficient for faster inference with decoder-only motion module

2. **Motion Module**: For optimal temporal coherence, enable the motion module in Stage 2+ of training.
   - Set `use_motion_module: true`
   - For efficient inference, consider `motion_module_decoder_only: true`

3. **Loss Weights Balancing**:
   - `recon_loss_weight`: Primary reconstruction loss (typically 1.0)
   - `perceptual_loss_weight`: Controls perceptual quality (typically 0.1)
   - `sync_loss_weight`: Controls lip sync quality (typically 0.05)
   - `trepa_loss_weight`: Controls temporal consistency (typically 0-10)

4. **Inference Optimization**:
   - Adjust `inference_steps` (20 is default) to balance quality and speed
   - Set `guidance_scale` between 1.0-3.0 to control adherence to audio conditioning

Sources: [configs/unet/stage1.yaml:24-32](), [configs/unet/stage2.yaml:24-32](), [configs/unet/stage2_efficient.yaml:24-32](), [configs/unet/stage1.yaml:85-86](), [configs/unet/stage2.yaml:85-86](), [configs/unet/stage2_efficient.yaml:85-88]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eval/detectors/s3fd/__init__.py
- eval/eval_fvd.py
- eval/fvd.py
- eval/syncnet/syncnet_eval.py

</details>



This page documents the evaluation system used to assess the quality and performance of LatentSync's lip synchronization outputs. It covers the metrics, tools, and methodologies for quantitatively measuring lip-sync accuracy, visual quality, and temporal consistency.

## Overview of Evaluation Metrics

LatentSync employs several complementary metrics to comprehensively evaluate different aspects of lip synchronization:

```mermaid
flowchart TD
    subgraph "Evaluation Metrics"
        SyncConf["Sync Confidence Score"]
        SyncNetAcc["SyncNet Accuracy"]
        FVD["Fréchet Video Distance (FVD)"]
    end

    subgraph "Measured Aspects"
        LipSync["Lip-Sync Accuracy"]
        VisualQ["Visual Quality"]
        TempCons["Temporal Consistency"]
    end

    SyncConf --> LipSync
    SyncNetAcc --> LipSync
    FVD --> VisualQ
    FVD --> TempCons
```

Sources: [README.md:185-199]()

## SyncNet Evaluation

The SyncNet evaluation system measures audio-visual synchronization quality using the `SyncNetEval` class, which provides both confidence scoring and offset detection capabilities.

### SyncNetEval Implementation

```mermaid
flowchart TD
    VideoInput["Input Video"] --> FFMPEGExtract["FFmpeg Frame & Audio Extraction"]
    FFMPEGExtract --> FrameProc["Frame Processing (224x224)"]
    FFMPEGExtract --> AudioProc["Audio Processing (16kHz, MFCC)"]
    
    FrameProc --> VisualFeat["Visual Feature Extraction"]
    AudioProc --> AudioFeat["Audio Feature Extraction"]
    
    VisualFeat --> DistCalc["Distance Calculation"]
    AudioFeat --> DistCalc
    
    DistCalc --> Results["Offset, Min Distance, Confidence"]
    
    subgraph "SyncNet Model Components"
        SyncNetS["S Model (forward_lip, forward_aud)"]
        Batching["Batch Processing"]
    end
    
    VisualFeat --> SyncNetS
    AudioFeat --> SyncNetS
    SyncNetS --> Batching
```

### Core Evaluation Methods

The `SyncNetEval` class provides several key methods:

| Method | Purpose | Returns |
|--------|---------|---------|
| `evaluate()` | Full video evaluation | offset, min_dist, confidence |
| `extract_feature()` | Feature extraction only | visual features |
| `loadParameters()` | Load model weights | - |

### Evaluation Process

The evaluation process involves:

1. **Video/Audio Extraction**: Uses FFmpeg to extract frames as JPEGs and audio as 16kHz WAV
2. **Feature Processing**: Processes video frames in 5-frame windows and audio in 20-frame MFCC windows
3. **Batch Processing**: Handles videos in configurable batch sizes for efficiency
4. **Distance Calculation**: Uses `calc_pdist()` function to compute pairwise distances across temporal shifts
5. **Confidence Scoring**: Derives confidence from median distance minus minimum distance

### Usage Example

```python
from eval.syncnet.syncnet_eval import SyncNetEval

# Initialize evaluator
evaluator = SyncNetEval(device="cuda")
evaluator.loadParameters("checkpoints/syncnet_model.pth")

# Evaluate a video
offset, min_dist, confidence = evaluator.evaluate(
    video_path="path/to/video.mp4",
    temp_dir="temp_eval",
    batch_size=20,
    vshift=15
)

print(f"AV Offset: {offset}")
print(f"Min Distance: {min_dist}")
print(f"Confidence: {confidence}")
```

Sources: [eval/syncnet/syncnet_eval.py:40-221]()

## Audio-Visual Offset Detection

The SyncNet evaluation system provides precise audio-visual offset detection capabilities through the `calc_pdist()` function, which measures temporal alignment between audio and visual features.

### Offset Calculation Implementation

```mermaid
flowchart LR
    VisualFeat["Visual Features"] --> PadAudio["Pad Audio Features"]
    AudioFeat["Audio Features"] --> PadAudio
    PadAudio --> WindowedDist["Windowed Distance Calculation"]
    WindowedDist --> MeanDist["Mean Distance per Shift"]
    MeanDist --> MinIndex["Find Minimum Distance Index"]
    MinIndex --> OffsetCalc["Calculate AV Offset"]
    
    subgraph "Parameters"
        VShift["vshift=15 (default)"]
        WinSize["window_size = 2*vshift + 1"]
    end
    
    VShift --> WindowedDist
    WinSize --> WindowedDist
```

### Distance Calculation Process

The offset detection uses a sliding window approach:

1. **Feature Padding**: Audio features are padded with `vshift` frames on each side
2. **Windowed Comparison**: For each video frame, compare against a window of audio features
3. **Distance Computation**: Calculate pairwise distances using L2 norm
4. **Offset Determination**: The shift that minimizes distance indicates the optimal offset

### Technical Details

- **Default vshift**: 15 frames (configurable)
- **Window size**: 31 frames (2*vshift + 1)
- **Distance metric**: L2 pairwise distance via `torch.nn.functional.pairwise_distance`
- **Optimization**: Uses batch processing for efficiency

Sources: [eval/syncnet/syncnet_eval.py:21-34](), [eval/syncnet/syncnet_eval.py:143-158]()

## Fréchet Video Distance (FVD) Evaluation

FVD measures visual quality and temporal consistency by comparing feature distributions between real and generated videos using an I3D model.

### FVD Implementation Architecture

```mermaid
flowchart TD
    RealVideos["Real Videos Directory"]
    FakeVideos["Generated Videos Directory"]
    
    subgraph "FVD Class Pipeline"
        FaceDetectMP["MediaPipe Face Detection"]
        FrameExtract["Extract Frames 20-36 (16 frames)"]
        FaceResize["Resize Faces to 224x224"]
        Normalize["Normalize to [0,1]"]
        StackVideos["Stack Video Tensors"]
    end
    
    subgraph "Core FVD Computation"
        I3DModel["I3D TorchScript Model"]
        FeatureExtract["Extract Features"]
        ComputeStats["Compute Statistics (μ, Σ)"]
        FVDCalc["Calculate FVD Score"]
    end
    
    RealVideos --> FaceDetectMP
    FakeVideos --> FaceDetectMP
    FaceDetectMP --> FrameExtract
    FrameExtract --> FaceResize
    FaceResize --> Normalize
    Normalize --> StackVideos
    StackVideos --> I3DModel
    I3DModel --> FeatureExtract
    FeatureExtract --> ComputeStats
    ComputeStats --> FVDCalc
```

### FVD Class Methods

The `FVD` class provides the following methods:

| Method | Purpose | Input/Output |
|--------|---------|--------------|
| `detect_face()` | Face detection in single image | image → cropped face |
| `detect_video()` | Face detection in video frames | video_path → face tensor |
| `detect_videos()` | Batch video processing | directory → stacked video tensors |

### Core FVD Computation

The FVD calculation uses two main functions from `eval/fvd.py`:

#### compute_our_fvd()
```python
def compute_our_fvd(videos_fake, videos_real, device="cuda"):
    # Load I3D model
    i3d_model = torch.jit.load("checkpoints/auxiliary/i3d_torchscript.pt")
    
    # Extract features
    feats_fake = i3d_model(videos_fake, return_features=True)
    feats_real = i3d_model(videos_real, return_features=True)
    
    # Compute FVD
    return compute_fvd(feats_fake, feats_real)
```

#### compute_fvd()
The FVD score is calculated using the Fréchet distance formula:
- **Mean difference**: `m = ||μ_fake - μ_real||²`
- **Covariance term**: `s = sqrt(Σ_fake * Σ_real)`
- **FVD score**: `m + trace(Σ_fake + Σ_real - 2*s)`

### Usage Example

```python
from eval.eval_fvd import eval_fvd

# Evaluate FVD between real and generated videos
eval_fvd("path/to/real/videos", "path/to/generated/videos")
# Output: FVD: 123.456
```

### Technical Specifications

- **Frame extraction**: Frames 20-36 (16 consecutive frames)
- **Face resolution**: 224×224 pixels
- **Model**: I3D TorchScript model (`checkpoints/auxiliary/i3d_torchscript.pt`)
- **Tensor format**: (batch, channels, frames, height, width)
- **Lower scores**: Indicate better quality

Sources: [eval/eval_fvd.py:25-98](), [eval/fvd.py:28-46](), [eval/fvd.py:10-25]()

## Face Detection Systems

The evaluation pipeline uses two distinct face detection systems depending on the evaluation task.

### S3FD Face Detector

The `S3FD` class provides robust face detection for evaluation tasks requiring high accuracy:

```mermaid
flowchart TB
    InputImage["Input Image"] --> Preprocessing["Multi-scale Preprocessing"]
    
    subgraph "S3FD Processing"
        ScaleLoop["Scale Loop (scales=[1])"]
        ImageNorm["Image Normalization"]
        S3FDNet["S3FDNet Forward Pass"]
        ConfThresh["Confidence Threshold (0.8)"]
        NMSFilter["Non-Maximum Suppression"]
    end
    
    Preprocessing --> ScaleLoop
    ScaleLoop --> ImageNorm
    ImageNorm --> S3FDNet
    S3FDNet --> ConfThresh
    ConfThresh --> NMSFilter
    NMSFilter --> BBoxes["Face Bounding Boxes"]
```

#### S3FD Implementation Details

- **Model path**: `checkpoints/auxiliary/sfd_face.pth`
- **Confidence threshold**: 0.8 (default)
- **Image preprocessing**: Mean subtraction with `[104.0, 117.0, 123.0]`
- **Color channel order**: BGR → RGB → BGR conversion
- **NMS threshold**: 0.1 for overlap filtering

#### S3FD Usage

```python
from eval.detectors.s3fd import S3FD

detector = S3FD(device="cuda")
bboxes = detector.detect_faces(image, conf_th=0.8, scales=[1])
# Returns: array of [x1, y1, x2, y2, confidence]
```

### MediaPipe Face Detector

The FVD evaluation uses MediaPipe for efficient face detection:

```mermaid
flowchart LR
    VideoFrame["Video Frame"] --> MPDetection["MediaPipe Detection"]
    MPDetection --> RelativeBBox["Relative Bounding Box"]
    RelativeBBox --> AbsoluteCoords["Convert to Absolute Coordinates"]
    AbsoluteCoords --> CropFace["Crop Face Region"]
    CropFace --> ResizedFace["Resized Face (224x224)"]
```

#### MediaPipe Configuration

- **Model selection**: 0 (short-range model)
- **Minimum confidence**: 0.5
- **Processing**: Uses first detected face only
- **Coordinate system**: Relative coordinates converted to absolute

#### Error Handling

Both detectors implement robust error handling:
- **S3FD**: Returns empty array if no faces detected
- **MediaPipe**: Raises `RuntimeError("Face not detected")` if no faces found

Sources: [eval/detectors/s3fd/__init__.py:14-63](), [eval/eval_fvd.py:25-52]()

## Evaluation Workflow and Integration

The evaluation system integrates multiple metrics to provide comprehensive assessment of lip-sync quality.

### Complete Evaluation Pipeline

```mermaid
flowchart TD
    subgraph "Input Data"
        RealVideos["Real Videos"]
        GeneratedVideos["Generated Videos"]
        AudioTracks["Audio Tracks"]
    end
    
    subgraph "Evaluation Metrics"
        SyncNetEval["SyncNetEval.evaluate()"]
        FVDEval["eval_fvd()"]
        FeatureExtract["SyncNetEval.extract_feature()"]
    end
    
    subgraph "Evaluation Results"
        SyncMetrics["AV Offset, Confidence, Min Distance"]
        FVDScore["FVD Score"]
        VisualFeatures["Visual Features"]
    end
    
    GeneratedVideos --> SyncNetEval
    AudioTracks --> SyncNetEval
    SyncNetEval --> SyncMetrics
    
    RealVideos --> FVDEval
    GeneratedVideos --> FVDEval
    FVDEval --> FVDScore
    
    GeneratedVideos --> FeatureExtract
    FeatureExtract --> VisualFeatures
```

### Evaluation Metrics Summary

| Metric | Implementation | Output | Interpretation |
|--------|----------------|--------|----------------|
| **Sync Confidence** | `SyncNetEval.evaluate()` | confidence score | Higher = better sync |
| **AV Offset** | `SyncNetEval.evaluate()` | frame offset | 0 = perfect alignment |
| **Min Distance** | `SyncNetEval.evaluate()` | minimum distance | Lower = better sync |
| **FVD Score** | `eval_fvd()` | FVD value | Lower = better quality |

### Batch Evaluation Example

```python
# Evaluate multiple videos
from eval.eval_fvd import eval_fvd
from eval.syncnet.syncnet_eval import SyncNetEval

# Initialize SyncNet evaluator
sync_evaluator = SyncNetEval(device="cuda")
sync_evaluator.loadParameters("checkpoints/syncnet_model.pth")

# Evaluate individual videos
for video_path in video_list:
    offset, min_dist, conf = sync_evaluator.evaluate(
        video_path, 
        temp_dir=f"temp_{video_idx}",
        batch_size=20
    )
    print(f"Video {video_idx}: Offset={offset}, Confidence={conf:.3f}")

# Evaluate FVD on directories
eval_fvd("real_videos/", "generated_videos/")
```

### Performance Considerations

- **SyncNet Evaluation**: Uses temporary directories for FFmpeg extraction; cleanup handled automatically
- **FVD Evaluation**: Requires sufficient GPU memory for I3D model inference
- **Batch Processing**: Configurable batch sizes for memory management
- **Face Detection**: May fail on extreme poses or poor lighting conditions

### Model Dependencies

The evaluation system requires several pre-trained models:

| Model | Path | Purpose |
|-------|------|---------|
| **SyncNet** | `checkpoints/syncnet_model.pth` | Audio-visual sync evaluation |
| **S3FD** | `checkpoints/auxiliary/sfd_face.pth` | Face detection |
| **I3D** | `checkpoints/auxiliary/i3d_torchscript.pt` | FVD feature extraction |

Sources: [eval/eval_fvd.py:87-98](), [eval/syncnet/syncnet_eval.py:47-158](), [eval/detectors/s3fd/__init__.py:16-27]()

## Important Considerations

- **Data Processing Requirements**: Test data must be processed through LatentSync's pipeline before evaluation to ensure fair comparison.
- **Face Detection Reliability**: Evaluation metrics depend on reliable face detection, which may be affected by extreme pose, lighting, or occlusion.
- **Batch Size for FVD**: When computing FVD, ensure that a sufficiently large batch of videos is used to get statistically meaningful results.
- **Subjectivity of Lip-Sync**: While these metrics provide quantitative measures, human perception of lip-sync quality may vary, so subjective evaluation can be a valuable complement.

Sources: [README.md:197-199](), [eval/eval_fvd.py:54-68]()

---

# Page: Utilities and Helper Tools

# Utilities and Helper Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- latentsync/utils/affine_transform.py
- latentsync/utils/image_processor.py
- latentsync/utils/util.py

</details>



This page documents the various utility functions and helper tools in the LatentSync repository that support the core functionality of audio-conditioned latent diffusion for lip synchronization. These utilities provide essential functionality for file operations, video/audio processing, distributed training, and more.

For information about the core components of the system, see [Core Components](#2.1). For details on the data flow during inference and training, see [Data Flow](#2.2).

## Overview of Utility Categories

The LatentSync repository includes several categories of utility functions that support different aspects of the system:

```mermaid
graph TD
    subgraph "Utility Categories"
        FileIO["File I/O Utilities"]
        VideoProc["Video Processing Utilities"]
        AudioProc["Audio Processing Utilities"]
        ImageProc["Image Processing Utilities"]
        AffineTransform["Affine Transform Utilities"]
        FaceDetect["Face Detection Utilities"]
        DistTraining["Distributed Training Utilities"]
        ModelUtils["Model and Inference Utilities"]
        VisDeb["Visualization and Debugging"]
        DepMan["Dependency Management"]
    end
    
    subgraph "Core System Components"
        Pipeline["LipsyncPipeline"]
        Training["Training Subsystem"]
        Inference["Inference Subsystem"]
        Evaluation["Evaluation Subsystem"]
    end
    
    FileIO --> Pipeline
    FileIO --> Training
    FileIO --> Inference
    
    VideoProc --> Pipeline
    VideoProc --> Training
    VideoProc --> Inference
    
    AudioProc --> Pipeline
    AudioProc --> Training
    
    ImageProc --> Pipeline
    ImageProc --> Inference
    
    AffineTransform --> ImageProc
    AffineTransform --> Pipeline
    
    FaceDetect --> ImageProc
    FaceDetect --> Pipeline
    
    DistTraining --> Training
    
    ModelUtils --> Pipeline
    ModelUtils --> Inference
    ModelUtils --> Training
    
    VisDeb --> Training
    VisDeb --> Evaluation
    
    DepMan --> Pipeline
    DepMan --> Inference
```

Sources: [latentsync/utils/util.py](), [latentsync/utils/image_processor.py](), [latentsync/utils/affine_transform.py]()

## File I/O Utilities

The File I/O utilities provide functions for reading and writing various types of files used in the LatentSync system.

### JSON File Handling

- `read_json(filepath)`: Reads a JSON file and returns its contents as a Python dictionary
  - Input: Path to JSON file
  - Output: Parsed JSON as a Python dictionary

Sources: [latentsync/utils/util.py:40-43]()

### Video File Handling

- `read_video(video_path, change_fps=True, use_decord=True)`: Reads a video file, optionally standardizing the frame rate to 25 FPS
  - Uses ffmpeg to convert video frame rate if `change_fps` is True
  - Delegates to either `read_video_decord` or `read_video_cv2` based on the `use_decord` parameter

- `read_video_decord(video_path)`: Reads video frames using the Decord library
  - Returns frames as a NumPy array

- `read_video_cv2(video_path)`: Reads video frames using OpenCV
  - Converts BGR frames to RGB format
  - Returns frames as a NumPy array

- `write_video(video_output_path, video_frames, fps)`: Writes video frames to a file using imageio
  - Uses H.264 codec with quality settings

- `write_video_cv2(video_output_path, video_frames, fps)`: Writes video frames to a file using OpenCV
  - Converts RGB frames to BGR format for OpenCV compatibility

- `gather_video_paths_recursively(input_dir)`: Recursively finds all MP4 files in a directory
  - Returns a list of absolute file paths

- `gather_video_paths(input_dir, paths)`: Helper function used by `gather_video_paths_recursively`
  - Recursively adds video file paths to the provided list

Sources: [latentsync/utils/util.py:46-63](), [latentsync/utils/util.py:66-70](), [latentsync/utils/util.py:73-100](), [latentsync/utils/util.py:115-126](), [latentsync/utils/util.py:128-136](), [latentsync/utils/util.py:246-259]()

### Audio File Handling

- `read_audio(audio_path, audio_sample_rate=16000)`: Reads an audio file using Decord's AudioReader
  - Converts audio to mono and the specified sample rate
  - Returns a PyTorch tensor of audio samples

Sources: [latentsync/utils/util.py:103-112]()

## Video and Audio Processing Flow

The following diagram illustrates how the file I/O utilities are used in a typical processing pipeline:

```mermaid
flowchart LR
    subgraph "Video Processing Flow"
        VideoInput["Input Video Path"] --> check_fps["check_video_fps()"]
        check_fps --> read_video["read_video()"]
        read_video --> ProcessedFrames["Video Frames Array"]
        ProcessedFrames --> ModelProcessing["Model Processing"]
        ModelProcessing --> OutputFrames["Output Frames"]
        OutputFrames --> write_video["write_video()"]
        write_video --> FinalVideo["Final Video File"]
    end
    
    subgraph "Audio Processing Flow"
        AudioInput["Input Audio Path"] --> read_audio["read_audio()"]
        read_audio --> AudioSamples["Audio Samples Tensor"]
        AudioSamples --> FeatureExtraction["Feature Extraction"]
    end
```

Sources: [latentsync/utils/util.py:46-136](), [latentsync/utils/util.py:103-112]()

## Video Analysis and Processing Utilities

These utilities help with analyzing and processing video content:

- `check_video_fps(video_path)`: Checks if a video has a frame rate of 25 FPS
  - Raises a ValueError if the frame rate is not 25 FPS
  - Used to ensure consistent frame rates for processing

- `count_video_time(video_path)`: Calculates the duration of a video in seconds
  - Uses frame count and frame rate to determine duration

Sources: [latentsync/utils/util.py:161-166](), [latentsync/utils/util.py:262-267]()

## Distributed Training Utilities

The LatentSync system supports distributed training across multiple GPUs. These utilities facilitate the distributed training process:

```mermaid
flowchart LR
    subgraph "Distributed Training Flow"
        TrainingStart["Training Start"] --> init_dist["init_dist()"]
        init_dist --> TrainingLoop["Training Loop"]
        TrainingLoop --> LossCalculation["Loss Calculation"]
        LossCalculation --> gather_loss["gather_loss()"]
        gather_loss --> GlobalLoss["Global Average Loss"]
        TrainingProgress["Training Progress"] --> zero_rank_log["zero_rank_log()"]
    end
```

- `init_dist(backend="nccl", **kwargs)`: Initializes the distributed training environment
  - Sets up the process group using PyTorch's distributed module
  - Returns the local rank of the current process
  - Automatically selects the appropriate GPU for the current process

- `zero_rank_print(s)`: Prints a message only from the rank 0 process
  - Avoids duplicate output in multi-process environments

- `zero_rank_log(logger, message)`: Logs a message from the rank 0 process
  - Uses the provided logger object

- `gather_loss(loss, device)`: Gathers and averages loss values across all processes
  - Returns the global average loss

Sources: [latentsync/utils/util.py:138-148](), [latentsync/utils/util.py:151-158](), [latentsync/utils/util.py:235-243]()

## Model Utility Functions

These utilities support model operations and inference:

- `one_step_sampling(ddim_scheduler, pred_noise, timesteps, x_t)`: Performs one step of DDIM sampling
  - Implements the sampling algorithm from the DDIM paper
  - Computes predicted original sample from predicted noise
  - Handles different prediction types and optional clipping

- `cosine_loss(vision_embeds, audio_embeds, y)`: Calculates cosine similarity loss
  - Used in SyncNet training
  - Computes cosine similarity between vision and audio embeddings
  - Applies binary cross-entropy loss to the similarities

Sources: [latentsync/utils/util.py:168-185](), [latentsync/utils/util.py:215-220]()

## Visualization and Debugging Tools

These utilities help with visualizing results and debugging:

- `plot_loss_chart(save_path, *args)`: Creates and saves a plot of loss curves
  - Supports multiple loss lines with labels
  - Saves the plot to the specified path

- `save_image(image, save_path)`: Saves a tensor as an image
  - Normalizes the image tensor
  - Converts to uint8 format
  - Saves using PIL

- `red_text(text)`: Formats text in red for terminal output
  - Adds ANSI color codes to make text appear red in terminal

Sources: [latentsync/utils/util.py:188-201](), [latentsync/utils/util.py:204-209](), [latentsync/utils/util.py:223-232]()

## Dependency Management Utilities

These utilities help ensure required dependencies are installed and available:

- `check_ffmpeg_installed()`: Verifies that ffmpeg is installed
  - Tries to run `ffmpeg -version` to check installation
  - Raises FileNotFoundError with installation instructions if not found

- `check_model_and_download(ckpt_path, huggingface_model_id="ByteDance/LatentSync-1.5")`: Checks for model file and downloads it if needed
  - Uses Hugging Face CLI to download models from specified repository
  - Ensures model files are available for inference

Sources: [latentsync/utils/util.py:270-274](), [latentsync/utils/util.py:277-281]()

## Image Processing Utilities

The image processing utilities provide high-level interfaces for processing images and videos, including face detection, alignment, and affine transformations.

### ImageProcessor Class

The `ImageProcessor` class provides a unified interface for image preprocessing operations:

```mermaid
graph TD
    subgraph "ImageProcessor Components"
        ImageProcessor["ImageProcessor"]
        AlignRestore["AlignRestore"]
        FaceDetector["FaceDetector"]
        MaskLoader["load_fixed_mask()"]
    end
    
    subgraph "Processing Pipeline"
        InputImage["Input Image"] --> FaceDetection["Face Detection"]
        FaceDetection --> AffineTransform["Affine Transform"]
        AffineTransform --> Resize["Resize to Resolution"]
        Resize --> Normalize["Normalize [-1, 1]"]
        Normalize --> ApplyMask["Apply Fixed Mask"]
        ApplyMask --> OutputTensors["Pixel Values, Masked Values, Mask"]
    end
    
    ImageProcessor --> AlignRestore
    ImageProcessor --> FaceDetector
    ImageProcessor --> MaskLoader
    
    AlignRestore --> AffineTransform
    FaceDetector --> FaceDetection
    MaskLoader --> ApplyMask
```

Key methods in the `ImageProcessor` class:

- `__init__(resolution=512, device="cpu", mask_image=None)`: Initializes the processor with specified resolution and device
- `affine_transform(image)`: Performs face detection and alignment on a single image
- `preprocess_fixed_mask_image(image, affine_transform=False)`: Preprocesses an image with a fixed mask
- `prepare_masks_and_masked_images(images, affine_transform=False)`: Batch processes multiple images
- `process_images(images)`: Processes images without masking

### VideoProcessor Class

The `VideoProcessor` class extends image processing capabilities to entire videos:

- `__init__(resolution=512, device="cpu")`: Initializes with an `ImageProcessor` instance
- `affine_transform_video(video_path)`: Applies affine transformation to all frames in a video

Sources: [latentsync/utils/image_processor.py:34-101](), [latentsync/utils/image_processor.py:103-117]()

## Affine Transformation Utilities

The affine transformation utilities handle face alignment and restoration operations that are crucial for lip synchronization quality.

### AlignRestore Class

The `AlignRestore` class provides face alignment and restoration capabilities:

```mermaid
graph TD
    subgraph "AlignRestore Pipeline"
        InputImage["Input Image"] --> LandmarkDetection["Landmark Detection"]
        LandmarkDetection --> TemplateMatching["Template Matching"]
        TemplateMatching --> AffineMatrix["Affine Matrix Calculation"]
        AffineMatrix --> WarpFace["Warp Face to Template"]
        WarpFace --> AlignedFace["Aligned Face"]
        
        AlignedFace --> ProcessedFace["Processed Face"]
        ProcessedFace --> InverseWarp["Inverse Warp"]
        InverseWarp --> MaskBlending["Mask Blending"]
        MaskBlending --> RestoredImage["Restored Image"]
    end
    
    subgraph "Key Operations"
        transformation_from_points["transformation_from_points()"]
        align_warp_face["align_warp_face()"]
        restore_img["restore_img()"]
    end
    
    TemplateMatching --> transformation_from_points
    WarpFace --> align_warp_face
    InverseWarp --> restore_img
```

Key methods in the `AlignRestore` class:

- `__init__(align_points=3, resolution=256, device="cpu", dtype=torch.float16)`: Initializes with face template and processing parameters
- `align_warp_face(img, landmarks3, smooth=True)`: Aligns and warps a face to the template
- `restore_img(input_img, face, affine_matrix)`: Restores the processed face back to the original image
- `transformation_from_points(points1, points0, smooth=True, p_bias=None)`: Calculates affine transformation matrix between point sets

### Face Template and Alignment

The system uses a 3-point face template for alignment:
- Left eye center: derived from landmark points 43, 48, 49, 51, 50
- Right eye center: derived from landmark points 101-105  
- Nose center: derived from landmark points 74, 77, 83, 86

The face template is scaled based on the target resolution and crop ratio.

Sources: [latentsync/utils/affine_transform.py:10-145](), [latentsync/utils/image_processor.py:61-71]()

## Face Detection and Alignment Pipeline

The face detection and alignment pipeline combines multiple components to prepare faces for lip synchronization:

```mermaid
graph TD
    subgraph "Face Processing Pipeline"
        InputVideo["Input Video"] --> FaceDetector["FaceDetector"]
        FaceDetector --> Landmarks["106 Facial Landmarks"]
        Landmarks --> KeyPoints["Extract Key Points"]
        KeyPoints --> AlignRestore["AlignRestore"]
        AlignRestore --> AlignedFace["Aligned Face"]
        AlignedFace --> FixedMask["Apply Fixed Mask"]
        FixedMask --> ProcessedFrames["Processed Frames"]
        
        ProcessedFrames --> LipSyncModel["Lip Sync Model"]
        LipSyncModel --> GeneratedFrames["Generated Frames"]
        GeneratedFrames --> RestoreOriginal["Restore to Original"]
        RestoreOriginal --> FinalVideo["Final Video"]
    end
    
    subgraph "Mask Processing"
        MaskFile["mask.png"] --> LoadMask["load_fixed_mask()"]
        LoadMask --> ResizeMask["Resize to Resolution"]
        ResizeMask --> FixedMask
    end
```

The pipeline uses a fixed mask located at `latentsync/utils/mask.png` that defines the lip region to be modified during synthesis.

Sources: [latentsync/utils/image_processor.py:26-31](), [latentsync/utils/image_processor.py:54-71]()

## Mapping of Utility Functions to Source Files

The following diagram maps the utility functions in the LatentSync repository to their categories and source files:

```mermaid
graph TD
    subgraph "latentsync/utils/util.py"
        subgraph "File I/O Utilities"
            read_json["read_json()"]
            read_video["read_video()"]
            read_audio["read_audio()"]
            write_video["write_video()"]
            gather_paths["gather_video_paths_recursively()"]
        end
        
        subgraph "Video Processing"
            check_fps["check_video_fps()"]
            count_time["count_video_time()"]
            read_video_decord["read_video_decord()"]
            read_video_cv2["read_video_cv2()"]
            write_video_cv2["write_video_cv2()"]
        end
        
        subgraph "Distributed Training"
            init_dist["init_dist()"]
            zero_rank_print["zero_rank_print()"]
            zero_rank_log["zero_rank_log()"]
            gather_loss["gather_loss()"]
        end
        
        subgraph "Model Utilities"
            one_step_sampling["one_step_sampling()"]
            cosine_loss["cosine_loss()"]
        end
        
        subgraph "Visualization"
            plot_loss_chart["plot_loss_chart()"]
            save_image["save_image()"]
            red_text["red_text()"]
        end
        
        subgraph "Dependency Management"
            check_ffmpeg["check_ffmpeg_installed()"]
            check_model["check_model_and_download()"]
        end
    end
    
    subgraph "latentsync/utils/image_processor.py"
        subgraph "Image Processing Classes"
            ImageProcessor["ImageProcessor"]
            VideoProcessor["VideoProcessor"]
            load_fixed_mask["load_fixed_mask()"]
        end
    end
    
    subgraph "latentsync/utils/affine_transform.py"
        subgraph "Affine Transform Classes"
            AlignRestore["AlignRestore"]
        end
    end
    
    read_video --> read_video_decord
    read_video --> read_video_cv2
    gather_paths --> gather_video_paths["gather_video_paths()"]
    
    ImageProcessor --> AlignRestore
    VideoProcessor --> ImageProcessor
```

Sources: [latentsync/utils/util.py](), [latentsync/utils/image_processor.py](), [latentsync/utils/affine_transform.py]()

## Reference Table: Utility Functions

| Function Name | Category | Purpose | Input | Output |
|---------------|----------|---------|-------|--------|
| `read_json` | File I/O | Read JSON file | Filepath | Dictionary |
| `read_video` | File I/O | Read video file, optionally standardize FPS | Video path, change_fps flag, use_decord flag | NumPy array of frames |
| `read_video_decord` | File I/O | Read video using Decord | Video path | NumPy array of frames |
| `read_video_cv2` | File I/O | Read video using OpenCV | Video path | NumPy array of frames |
| `read_audio` | File I/O | Read audio file | Audio path, sample rate | PyTorch tensor of audio samples |
| `write_video` | File I/O | Write video using imageio | Output path, frames, FPS | None |
| `write_video_cv2` | File I/O | Write video using OpenCV | Output path, frames, FPS | None |
| `gather_video_paths_recursively` | File I/O | Find all MP4 files in directory | Input directory | List of file paths |
| `ImageProcessor.__init__` | Image Processing | Initialize image processor | Resolution, device, mask_image | ImageProcessor instance |
| `ImageProcessor.affine_transform` | Image Processing | Detect face and apply affine transform | Image tensor | Face tensor, bounding box, affine matrix |
| `ImageProcessor.preprocess_fixed_mask_image` | Image Processing | Preprocess single image with mask | Image tensor, affine_transform flag | Pixel values, masked values, mask |
| `ImageProcessor.prepare_masks_and_masked_images` | Image Processing | Batch process images with masks | Image batch, affine_transform flag | Pixel values batch, masked values batch, masks batch |
| `ImageProcessor.process_images` | Image Processing | Process images without masking | Image batch | Normalized pixel values |
| `VideoProcessor.__init__` | Image Processing | Initialize video processor | Resolution, device | VideoProcessor instance |
| `VideoProcessor.affine_transform_video` | Image Processing | Apply affine transform to video | Video path | Transformed video frames |
| `AlignRestore.__init__` | Affine Transform | Initialize face alignment | Align points, resolution, device, dtype | AlignRestore instance |
| `AlignRestore.align_warp_face` | Affine Transform | Align and warp face to template | Image, landmarks, smooth flag | Cropped face, affine matrix |
| `AlignRestore.restore_img` | Affine Transform | Restore face to original image | Input image, face, affine matrix | Restored image |
| `AlignRestore.transformation_from_points` | Affine Transform | Calculate affine transformation | Source points, target points, smooth flag | Affine matrix, bias |
| `load_fixed_mask` | Image Processing | Load and resize fixed mask | Resolution, mask path | Mask tensor |
| `init_dist` | Distributed Training | Initialize distributed environment | Backend (default "nccl") | Local rank |
| `zero_rank_print` | Distributed Training | Print only from rank 0 | Message | None |
| `zero_rank_log` | Distributed Training | Log only from rank 0 | Logger, message | None |
| `gather_loss` | Distributed Training | Gather and average loss | Local loss, device | Global average loss |
| `check_video_fps` | Video Processing | Verify video is 25 FPS | Video path | None (raises ValueError if not 25 FPS) |
| `count_video_time` | Video Processing | Calculate video duration | Video path | Duration in seconds |
| `one_step_sampling` | Model Utilities | Perform DDIM sampling step | Scheduler, noise, timesteps, x_t | Predicted original sample |
| `cosine_loss` | Model Utilities | Calculate cosine similarity loss | Vision embeddings, audio embeddings, targets | Loss tensor |
| `plot_loss_chart` | Visualization | Create and save loss plot | Save path, loss lines | None |
| `save_image` | Visualization | Save tensor as image | Image tensor, save path | None |
| `red_text` | Visualization | Format text in red | Text string | Red-formatted text string |
| `check_ffmpeg_installed` | Dependency Management | Verify ffmpeg installation | None | None (raises error if not installed) |
| `check_model_and_download` | Dependency Management | Check for model file and download | Checkpoint path, model ID | None |

Sources: [latentsync/utils/util.py](), [latentsync/utils/image_processor.py](), [latentsync/utils/affine_transform.py]()

## Usage Examples

The utility functions described in this document are used throughout the LatentSync system to support various operations:

1. **During Training**:
   - File I/O utilities read training data
   - Distributed training utilities coordinate across GPUs
   - Visualization tools track training progress
   - Model utilities help with loss calculation

2. **During Inference**:
   - Video processing utilities prepare input videos
   - Audio processing utilities extract audio features
   - File I/O utilities save the generated results
   - Dependency management ensures required components are available

3. **During Evaluation**:
   - Video analysis utilities help measure timing
   - Visualization tools help compare results

The utility functions form the backbone of the system, enabling the core components to focus on their specialized tasks while delegating common operations to these shared utility functions.

---

# Page: Version History and Updates

# Version History and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/changelog_v1.5.md
- docs/changelog_v1.6.md
- docs/syncnet_arch.md
- latentsync/models/stable_syncnet.py
- train_unet.sh

</details>



This document provides a comprehensive overview of LatentSync version history, documenting major releases, feature additions, performance improvements, and architectural changes across different versions of the system.

For information about the current system architecture and components, see [System Architecture](#2). For training procedures specific to each version, refer to [Training](#5).

## Version Overview

LatentSync has evolved through several major versions, each addressing specific performance issues and adding new capabilities:

| Version | Release Focus | Key Improvements | Resolution Support |
|---------|---------------|------------------|-------------------|
| 1.0 | Initial release | Basic lip-sync functionality | 256×256 |
| 1.5 | Temporal consistency & efficiency | Temporal layers, Chinese video support, VRAM optimization | 256×256 |
| 1.6 | Visual quality | High-resolution training, improved detail | 512×512 |

## Version 1.5 - Temporal Consistency and Efficiency

### Major Features

**Temporal Layer Integration**
Version 1.5 introduced properly implemented temporal layers to address temporal consistency issues. The previous version had a bug in the temporal layer implementation that was incorrectly blamed on the temporal layer concept itself.

**Chinese Video Support** 
Added Chinese language video data to the training dataset to improve performance on Chinese content, addressing numerous user reports of poor performance on Chinese videos.

**VRAM Optimization**
Reduced stage2 training VRAM requirements from >32GB to 20GB through multiple optimizations:

- Gradient checkpointing implementation in core components
- Replacement of xFormers with PyTorch native FlashAttention-2
- CUDA cache clearing after checkpoint loading
- Selective training of only temporal layer and audio cross-attention layer in stage2

### Technical Implementation

#### Gradient Checkpointing Integration

The `StableSyncNet` model was updated to support gradient checkpointing:

```python
class StableSyncNet(nn.Module):
    def __init__(self, config, gradient_checkpointing=False):
        super().__init__()
        self.audio_encoder = DownEncoder2D(
            # ... config parameters
            gradient_checkpointing=gradient_checkpointing,
        )
        self.visual_encoder = DownEncoder2D(
            # ... config parameters  
            gradient_checkpointing=gradient_checkpointing,
        )
```

#### Dependency Optimization

```mermaid
graph TD
    V14["LatentSync 1.4"] --> V15["LatentSync 1.5"]
    
    subgraph "Removed Dependencies"
        XFORMERS["xFormers"] 
        TRITON["Triton"]
    end
    
    subgraph "Added Dependencies"
        FLASH2["PyTorch FlashAttention-2"]
        DIFFUSERS_32["diffusers 0.32.2"]
    end
    
    V14 --> XFORMERS
    V14 --> TRITON
    V15 --> FLASH2
    V15 --> DIFFUSERS_32
    
    subgraph "Training Efficiency"
        VRAM_OLD["32GB+ VRAM Required"]
        VRAM_NEW["20GB VRAM Required"]
        RTX3090["RTX 3090 Compatible"]
    end
    
    V14 --> VRAM_OLD
    V15 --> VRAM_NEW
    V15 --> RTX3090
```

### Training Pipeline Changes

The stage2 training configuration was optimized with `configs/unet/stage2_efficient.yaml`:

```mermaid
graph TB
    subgraph "Stage 2 Training Evolution"
        FULL_PARAM["Full Parameter Fine-tuning<br/>(v1.4)"]
        SELECTIVE["Selective Training<br/>(v1.5)"]
        
        FULL_PARAM --> SELECTIVE
    end
    
    subgraph "Trainable Components v1.5"
        TEMPORAL["Temporal Layer"]
        AUDIO_CROSS["Audio Cross-Attention Layer"]
    end
    
    subgraph "Memory Optimizations"
        GRAD_CHECK["Gradient Checkpointing<br/>UNet, VAE, SyncNet, VideoMAE"]
        CUDA_CLEAR["CUDA Cache Clearing"]
        FLASH_ATTN["FlashAttention-2"]
    end
    
    SELECTIVE --> TEMPORAL
    SELECTIVE --> AUDIO_CROSS
    SELECTIVE --> GRAD_CHECK
    SELECTIVE --> CUDA_CLEAR
    SELECTIVE --> FLASH_ATTN
```

Sources: [docs/changelog_v1.5.md:9-16](), [latentsync/models/stable_syncnet.py:29-37]()

## Version 1.6 - High Resolution Support

### Resolution Upgrade

Version 1.6 addressed the blurry teeth and lips issue reported by users by upgrading the training dataset to 512×512 resolution videos. This was achieved without any changes to the model architecture or training strategy.

### Compatibility and Migration

The codebase maintains full compatibility between versions 1.5 and 1.6:

| Component | Version 1.5 | Version 1.6 | Migration Required |
|-----------|-------------|-------------|-------------------|
| Model Architecture | Unchanged | Unchanged | No |
| Training Strategy | Unchanged | Unchanged | No |
| Configuration | `resolution: 256` | `resolution: 512` | Yes |
| Checkpoints | v1.5 weights | v1.6 weights | Yes |

### Version Selection Process

```mermaid
graph TD
    INPUT["Input Requirements"] --> RESOLUTION_CHECK{Required Resolution?}
    
    RESOLUTION_CHECK -->|256x256| V15_PATH["Use LatentSync 1.5"]
    RESOLUTION_CHECK -->|512x512| V16_PATH["Use LatentSync 1.6"]
    
    V15_PATH --> V15_CONFIG["Load v1.5 checkpoint<br/>Set resolution: 256"]
    V16_PATH --> V16_CONFIG["Load v1.6 checkpoint<br/>Set resolution: 512"]
    
    V15_CONFIG --> INFERENCE["Run Inference"]
    V16_CONFIG --> INFERENCE
    
    subgraph "Configuration Files"
        UNET_CONFIG["configs/unet/stage2*.yaml"]
        RESOLUTION_PARAM["resolution parameter"]
    end
    
    V15_CONFIG --> UNET_CONFIG
    V16_CONFIG --> UNET_CONFIG
    UNET_CONFIG --> RESOLUTION_PARAM
```

Sources: [docs/changelog_v1.6.md:3-6]()

## Training Configuration Evolution

### Stage-based Training Evolution

```mermaid
graph TD
    subgraph "Training Stages Across Versions"
        STAGE1["Stage 1: Basic UNet Training"]
        STAGE2_V14["Stage 2 v1.4<br/>Full Parameter Training"]
        STAGE2_V15["Stage 2 v1.5<br/>Selective Training"]
        STAGE2_V16["Stage 2 v1.6<br/>High Resolution"]
    end
    
    STAGE1 --> STAGE2_V14
    STAGE2_V14 --> STAGE2_V15
    STAGE2_V15 --> STAGE2_V16
    
    subgraph "Configuration Files"
        STAGE1_CONFIG["configs/unet/stage1_512.yaml"]
        STAGE2_CONFIG["configs/unet/stage2_efficient.yaml"]
    end
    
    STAGE1 --> STAGE1_CONFIG
    STAGE2_V15 --> STAGE2_CONFIG
    STAGE2_V16 --> STAGE2_CONFIG
    
    subgraph "Hardware Requirements"
        V14_HW["32GB+ VRAM"]
        V15_HW["20GB VRAM<br/>RTX 3090"]
        V16_HW["20GB VRAM<br/>RTX 3090"]
    end
    
    STAGE2_V14 --> V14_HW
    STAGE2_V15 --> V15_HW
    STAGE2_V16 --> V16_HW
```

### Training Script Evolution

The training invocation has remained consistent across versions:

```bash
torchrun --nnodes=1 --nproc_per_node=1 --master_port=25679 -m scripts.train_unet \
    --unet_config_path "configs/unet/stage1_512.yaml"
```

Sources: [train_unet.sh:3-4](), [docs/changelog_v1.5.md:16]()

## Performance Improvements by Version

### Memory Usage Optimization

| Component | v1.4 | v1.5 | v1.6 |
|-----------|------|------|------|
| Stage2 Training VRAM | 32GB+ | 20GB | 20GB |
| Gradient Checkpointing | No | Yes | Yes |
| FlashAttention-2 | No | Yes | Yes |
| Selective Training | No | Yes | Yes |

### Quality Improvements

| Aspect | v1.4 | v1.5 | v1.6 |
|--------|------|------|------|
| Temporal Consistency | Limited | Improved | Improved |
| Chinese Video Support | Limited | Enhanced | Enhanced |
| Visual Detail | 256×256 | 256×256 | 512×512 |
| Lip/Teeth Clarity | Standard | Standard | Enhanced |

## Migration Guide

### From v1.5 to v1.6

1. **Update checkpoint path** in inference configuration
2. **Modify resolution parameter** in UNet config from 256 to 512
3. **No code changes required** - full backward compatibility maintained

### Hardware Requirements

All recent versions support training on RTX 3090 with 20GB VRAM when using the efficient stage2 configuration.

Sources: [docs/changelog_v1.5.md:1-22](), [docs/changelog_v1.6.md:1-6]()

## Future Version Considerations

The version history shows a clear progression toward efficiency and quality improvements while maintaining architectural compatibility. Future versions are likely to continue this pattern of optimization without breaking changes to the core pipeline structure.