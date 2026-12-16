<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 6 Inference · fetched 2026-11-12 -->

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

