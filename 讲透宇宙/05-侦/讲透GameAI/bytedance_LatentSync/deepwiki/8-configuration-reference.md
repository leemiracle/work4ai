<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/LatentSync · page 8 Configuration Reference · fetched 2026-11-12 -->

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

