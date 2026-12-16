<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 5 Training · fetched 2026-11-12 -->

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

