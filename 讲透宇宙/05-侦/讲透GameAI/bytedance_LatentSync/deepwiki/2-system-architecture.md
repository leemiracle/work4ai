<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 2 System Architecture · fetched 2026-11-12 -->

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

