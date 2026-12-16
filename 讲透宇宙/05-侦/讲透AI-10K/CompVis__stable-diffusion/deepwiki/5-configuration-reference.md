<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 5 Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/latent-diffusion/celebahq-ldm-vq-4.yaml](configs/latent-diffusion/celebahq-ldm-vq-4.yaml)
- [configs/latent-diffusion/cin-ldm-vq-f8.yaml](configs/latent-diffusion/cin-ldm-vq-f8.yaml)
- [configs/latent-diffusion/ffhq-ldm-vq-4.yaml](configs/latent-diffusion/ffhq-ldm-vq-4.yaml)
- [configs/latent-diffusion/lsun_bedrooms-ldm-vq-4.yaml](configs/latent-diffusion/lsun_bedrooms-ldm-vq-4.yaml)
- [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml](configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml)
- [models/ldm/semantic_synthesis256/config.yaml](models/ldm/semantic_synthesis256/config.yaml)

</details>



This document provides a comprehensive guide to the configuration system used in the Stable Diffusion repository. It explains the structure and options available in the YAML configuration files that control model architecture, training parameters, and inference settings. For information about command-line arguments that can override these configurations, see [Command-Line Arguments and Options](#3.3).

## Configuration File Overview

Stable Diffusion uses YAML configuration files to define model architecture, training parameters, and data processing pipelines. These files provide a declarative way to specify the entire experimental setup without modifying code.

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        config["Configuration File"] --> model["Model Configuration"]
        config --> data["Data Configuration"]
        config --> lightning["Lightning Configuration"]
        
        model --> base_params["Base Parameters"]
        model --> unet["UNet Configuration"]
        model --> first_stage["First Stage Model"]
        model --> cond_stage["Conditioning Stage"]
        
        data --> dataset["Dataset Settings"]
        data --> batch_size["Batch Size"]
        
        lightning --> callbacks["Callbacks"]
        lightning --> trainer["Trainer Settings"]
    end
```

Sources: [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:1-85](), [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml:1-91]()

## Model Configuration Structure

The `model` section is the most important part of the configuration file. It defines the core architecture and hyperparameters of the Stable Diffusion model. 

### Basic Model Parameters

```yaml
model:
  base_learning_rate: 2.0e-06
  target: ldm.models.diffusion.ddpm.LatentDiffusion
  params:
    linear_start: 0.0015
    linear_end: 0.0195
    num_timesteps_cond: 1
    log_every_t: 200
    timesteps: 1000
    first_stage_key: image
    image_size: 64
    channels: 3
    monitor: val/loss_simple_ema
```

Key parameters include:
- `base_learning_rate`: Base learning rate for optimization
- `target`: The Python class path to the model implementation
- `params`: Model-specific parameters
  - `linear_start` and `linear_end`: Define the noise schedule
  - `timesteps`: Number of diffusion steps
  - `image_size`: Size of the latent representation
  - `channels`: Number of channels in the latent space

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml:1-14](), [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:1-14]()

### UNet Configuration

The UNet is the backbone of the diffusion model, responsible for predicting noise during the denoising process.

```yaml
unet_config:
  target: ldm.modules.diffusionmodules.openaimodel.UNetModel
  params:
    image_size: 64
    in_channels: 3
    out_channels: 3
    model_channels: 224
    attention_resolutions:
    - 8
    - 4
    - 2
    num_res_blocks: 2
    channel_mult:
    - 1
    - 2
    - 3
    - 4
    num_head_channels: 32
```

Key UNet parameters:
- `image_size`: Spatial dimensions of the input
- `in_channels` and `out_channels`: Input and output channel dimensions
- `model_channels`: Base channel count for the model
- `attention_resolutions`: At which resolution levels to apply attention
- `num_res_blocks`: Number of residual blocks per resolution level
- `channel_mult`: Channel multipliers for each resolution level

Sources: [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:14-35](), [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml:29-41]()

### First Stage Model Configuration

The first stage model encodes images into the latent space and decodes latents back to images. Stable Diffusion supports two types of first stage models:

1. Vector Quantized (VQ) models
2. KL-regularized autoencoders

```mermaid
graph LR
    subgraph "First Stage Model Types"
        config["first_stage_config"] --> vq["VQModelInterface"]
        config --> kl["AutoencoderKL"]
        
        vq --> vq_params["VQ Parameters:
        - embed_dim
        - n_embed
        - ckpt_path"]
        
        kl --> kl_params["KL Parameters:
        - embed_dim
        - monitor
        - ckpt_path"]
        
        vq_params --> ddconfig1["DDConfig:
        - resolution
        - z_channels
        - ch_mult
        - etc."]
        
        kl_params --> ddconfig2["DDConfig:
        - double_z
        - resolution
        - z_channels
        - etc."]
    end
```

Example VQ Model configuration:
```yaml
first_stage_config:
  target: ldm.models.autoencoder.VQModelInterface
  params:
    embed_dim: 3
    n_embed: 8192
    ckpt_path: models/first_stage_models/vq-f4/model.ckpt
    ddconfig:
      double_z: false
      z_channels: 3
      resolution: 256
      in_channels: 3
      out_ch: 3
      ch: 128
      ch_mult:
      - 1
      - 2
      - 4
      num_res_blocks: 2
      attn_resolutions: []
      dropout: 0.0
```

Example KL Model configuration:
```yaml
first_stage_config:
  target: ldm.models.autoencoder.AutoencoderKL
  params:
    embed_dim: 4
    monitor: "val/rec_loss"
    ckpt_path: "models/first_stage_models/kl-f8/model.ckpt"
    ddconfig:
      double_z: True
      z_channels: 4
      resolution: 256
      in_channels: 3
      out_ch: 3
      ch: 128
      ch_mult: [ 1,2,4,4 ]
      num_res_blocks: 2
      attn_resolutions: [ ]
      dropout: 0.0
```

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml:36-58](), [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml:43-62]()

### Conditioning Stage Configuration

The conditioning stage defines how conditioning information (like text prompts or class labels) is processed and incorporated into the diffusion model.

```mermaid
graph TD
    subgraph "Conditioning Types"
        cond["cond_stage_config"] --> unconditional["__is_unconditional__"]
        cond --> class_embed["ClassEmbedder"]
        cond --> spatial["SpatialRescaler"]
        
        class_embed --> class_params["Parameters:
        - embed_dim
        - key"]
        
        spatial --> spatial_params["Parameters:
        - n_stages
        - in_channels
        - out_channels"]
    end
```

Types of conditioning:
1. Unconditional generation:
   ```yaml
   cond_stage_config: __is_unconditional__
   ```

2. Class conditioning:
   ```yaml
   cond_stage_config:
     target: ldm.modules.encoders.modules.ClassEmbedder
     params:
       embed_dim: 512
       key: class_label
   ```

3. Spatial conditioning (e.g., for semantic synthesis):
   ```yaml
   cond_stage_config:
     target: ldm.modules.encoders.modules.SpatialRescaler
     params:
       n_stages: 2
       in_channels: 182
       out_channels: 3
   ```

Key parameters for conditioning:
- `cond_stage_key`: Specifies the key for conditioning (e.g., `"class_label"`, `"segmentation"`)
- `cond_stage_trainable`: Whether the conditioning stage is trainable
- `conditioning_key`: How conditioning is incorporated (e.g., `"crossattn"` for cross-attention)

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml:59](), [configs/latent-diffusion/cin-ldm-vq-f8.yaml:65-69](), [models/ldm/semantic_synthesis256/config.yaml:54-59]()

## Data Configuration

The `data` section defines dataset loading, preprocessing, and batching parameters.

```yaml
data:
  target: main.DataModuleFromConfig
  params:
    batch_size: 48
    num_workers: 5
    wrap: false
    train:
      target: taming.data.faceshq.CelebAHQTrain
      params:
        size: 256
    validation:
      target: taming.data.faceshq.CelebAHQValidation
      params:
        size: 256
```

Key parameters:
- `batch_size`: Number of samples per batch
- `num_workers`: Number of worker processes for data loading
- `wrap`: Whether to wrap the dataset
- `train` and `validation`: Dataset configurations for training and validation sets
  - `target`: The Python class path to the dataset implementation
  - `params`: Dataset-specific parameters (typically includes `size` for image resolution)

Available dataset implementations:
- `taming.data.faceshq.CelebAHQTrain` / `CelebAHQValidation`
- `taming.data.faceshq.FFHQTrain` / `FFHQValidation`
- `ldm.data.lsun.LSUNBedroomsTrain` / `LSUNBedroomsValidation`
- `ldm.data.lsun.LSUNChurchesTrain` / `LSUNChurchesValidation`
- `ldm.data.imagenet.ImageNetTrain` / `ImageNetValidation`

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml:60-73](), [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:59-72](), [configs/latent-diffusion/cin-ldm-vq-f8.yaml:70-85]()

## Lightning Configuration

The `lightning` section configures PyTorch Lightning's trainer and callbacks, which handle the training loop and logging.

```yaml
lightning:
  callbacks:
    image_logger:
      target: main.ImageLogger
      params:
        batch_frequency: 5000
        max_images: 8
        increase_log_steps: False

  trainer:
    benchmark: True
```

Key components:
- `callbacks`: Definitions of Lightning callbacks
  - `image_logger`: Logs generated images during training
    - `batch_frequency`: How often to log images
    - `max_images`: Maximum number of images to log
- `trainer`: Configuration for PyTorch Lightning's Trainer
  - `benchmark`: Whether to use cudnn benchmark for improved speed

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml:76-85](), [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml:80-91]()

## Learning Rate Scheduler

Some configurations include a scheduler for adjusting the learning rate during training:

```yaml
scheduler_config:
  target: ldm.lr_scheduler.LambdaLinearScheduler
  params:
    warm_up_steps: [10000]
    cycle_lengths: [10000000000000]
    f_start: [1.e-6]
    f_max: [1.]
    f_min: [1.]
```

Key parameters:
- `warm_up_steps`: Number of steps for the warm-up phase
- `cycle_lengths`: Length of scheduler cycles
- `f_start`, `f_max`, `f_min`: Start, maximum, and minimum scaling factors

Sources: [configs/latent-diffusion/lsun_churches-ldm-kl-8.yaml:20-27]()

## Configuration for Specific Use Cases

The repository includes several pre-defined configurations for different use cases. Here's how they differ:

```mermaid
graph TD
    subgraph "Configuration Types"
        root["configs/"] --> ldm["latent-diffusion/"]
        
        ldm --> unconditional["Unconditional Generation:
        - celebahq-ldm-vq-4.yaml
        - ffhq-ldm-vq-4.yaml
        - lsun_bedrooms-ldm-vq-4.yaml
        - lsun_churches-ldm-kl-8.yaml"]
        
        ldm --> conditional["Conditional Generation:
        - cin-ldm-vq-f8.yaml (Class Labels)"]
        
        root --> semantic["models/ldm/semantic_synthesis256/config.yaml
        (Semantic Segmentation Maps)"]
    end
```

### Unconditional Generation

For generating images without conditioning:
- Use configurations with `cond_stage_config: __is_unconditional__`
- Examples: `celebahq-ldm-vq-4.yaml`, `ffhq-ldm-vq-4.yaml`, etc.

### Class-Conditional Generation

For generating images conditioned on class labels:
- Use configurations with `ClassEmbedder` as the conditioning stage
- Set `cond_stage_key: "class_label"` and `conditioning_key: "crossattn"`
- Example: `cin-ldm-vq-f8.yaml`

### Semantic Image Synthesis

For generating images based on semantic segmentation maps:
- Use configurations with `SpatialRescaler` as the conditioning stage
- Set `cond_stage_key: "segmentation"` and typically `concat_mode: true`
- Example: `models/ldm/semantic_synthesis256/config.yaml`

Sources: [configs/latent-diffusion/celebahq-ldm-vq-4.yaml](), [configs/latent-diffusion/cin-ldm-vq-f8.yaml](), [models/ldm/semantic_synthesis256/config.yaml]()

## Configuration File Relationships to Code

The configuration files directly map to Python classes in the codebase. The `target` fields specify the class paths, and the `params` dictionaries are passed as keyword arguments to initialize these classes.

```mermaid
graph LR
    subgraph "Configuration to Code Mapping"
        config["YAML Configuration"] --> target["target: path.to.Class"]
        config --> params["params: {...}"]
        
        target --> class["Python Class"]
        params --> init["__init__(**params)"]
        
        class --> instance["Initialized Instance"]
        init --> instance
    end
```

Example mappings:
- `target: ldm.models.diffusion.ddpm.LatentDiffusion` → `from ldm.models.diffusion.ddpm import LatentDiffusion`
- `target: ldm.modules.diffusionmodules.openaimodel.UNetModel` → `from ldm.modules.diffusionmodules.openaimodel import UNetModel`
- `target: ldm.models.autoencoder.VQModelInterface` → `from ldm.models.autoencoder import VQModelInterface`

The main entry point (`main.py`) loads these configurations and instantiates the objects according to the specified targets and parameters.

Sources: [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:3](), [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:15](), [configs/latent-diffusion/ffhq-ldm-vq-4.yaml:37]()

## Best Practices for Configuration

When working with Stable Diffusion configurations:

1. **Start with an existing configuration** that is closest to your use case
2. **Modify one section at a time** and understand its impact
3. **Check parameter compatibility** between related sections (e.g., ensure image sizes match between UNet and first stage model)
4. **Keep track of model checkpoints** that correspond to specific configurations
5. **Consider computational requirements** when adjusting model size parameters (e.g., `model_channels`, `attention_resolutions`)

For more information on training the model with custom configurations, see [Training Pipeline](#6.2).

---

