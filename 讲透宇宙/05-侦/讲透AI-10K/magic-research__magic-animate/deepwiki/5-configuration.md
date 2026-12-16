<!-- source: DeepWiki mcp.deepwiki.com · repo magic-research/magic-animate · page 5 Configuration · fetched 2026-11-19 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/inference/inference.yaml](configs/inference/inference.yaml)
- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



The MagicAnimate system uses YAML-based configuration files to control the animation generation process. This page documents the configuration system, explaining the available parameters and how they affect the animation output and performance.

For information about using the configured system, see [Usage](#3).

## Configuration System Overview

MagicAnimate utilizes two primary configuration files:

1. **Animation Configuration** (`animation.yaml`): Controls model paths, input/output settings, and high-level animation parameters
2. **Inference Configuration** (`inference.yaml`): Defines technical parameters for the diffusion model and temporal attention mechanisms

```mermaid
graph TD
    subgraph "Configuration System"
        AC["Animation Config<br>(animation.yaml)"] --> AP["Animation Pipeline"]
        AC -->|"references"| IC["Inference Config<br>(inference.yaml)"]
        IC --> AP
    end
    
    subgraph "Key Configuration Areas"
        MP["Model Paths"]
        IP["Input Parameters"]
        AP["Animation Parameters"] 
        DP["Diffusion Parameters"]
        TP["Temporal Parameters"]
        OP["Output Settings"]
    end
    
    AC --> MP
    AC --> IP
    AC --> AP
    AC --> OP
    IC --> DP
    IC --> TP
```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Animation Configuration File

The main configuration file (`animation.yaml`) defines paths to pre-trained models, input data sources, and core animation parameters. This file serves as the primary entry point for configuring the animation process.

### Model Paths

These parameters specify paths to the required pre-trained models:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pretrained_model_path` | Base Stable Diffusion model | "pretrained_models/stable-diffusion-v1-5" |
| `pretrained_vae_path` | VAE model (autoencoder) | "pretrained_models/sd-vae-ft-mse" |
| `pretrained_controlnet_path` | DensePose ControlNet | "pretrained_models/MagicAnimate/densepose_controlnet" |
| `pretrained_appearance_encoder_path` | Appearance encoder | "pretrained_models/MagicAnimate/appearance_encoder" |
| `pretrained_unet_path` | Custom UNet (if used) | "" (empty = use base model's UNet) |
| `motion_module` | Temporal attention module | "pretrained_models/MagicAnimate/temporal_attention/temporal_attention.ckpt" |

Sources: [configs/prompts/animation.yaml:1-7]()

### Input Data Configuration

These parameters define the source materials for animation:

| Parameter | Description | Type |
|-----------|-------------|------|
| `source_image` | Paths to source images containing the appearance to animate | List of strings |
| `video_path` | Paths to driving videos with DensePose motion sequences | List of strings |

Example:
```yaml
source_image:
  - "inputs/applications/source_image/monalisa.png"
  - "inputs/applications/source_image/demo4.png"
video_path:
  - "inputs/applications/driving/densepose/running.mp4"
  - "inputs/applications/driving/densepose/demo4.mp4"
```

Sources: [configs/prompts/animation.yaml:17-28]()

### Animation Core Parameters

These parameters control the fundamental aspects of the animation generation:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `fusion_blocks` | Which fusion blocks to use for appearance and motion integration | "midup" |
| `seed` | Random seed(s) for reproducibility | [1] |
| `steps` | Number of diffusion steps | 25 |
| `guidance_scale` | Controls adherence to guidance signal | 7.5 |
| `size` | Output resolution (pixels) | 512 |

Sources: [configs/prompts/animation.yaml:11-15,31]()

### Frame Processing Parameters

These parameters control how frames are selected and processed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `L` | Total number of frames to process | 16 |
| `S` | Frame stride (to skip frames) | 1 |
| `I` | Starting frame index | 0 |
| `offset` | Frame offset | 0 |
| `max_length` | Maximum sequence length (null = no limit) | null |
| `clip` | Frame clipping parameter | 0 |

Sources: [configs/prompts/animation.yaml:32-37]()

### Output Configuration

These parameters control output file generation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `savename` | Custom name for output file | null (automatic naming) |
| `video_type` | Type of video processing | "condition" |
| `invert_video` | Whether to invert the video | false |
| `save_individual_videos` | Save each animation separately | false |

Sources: [configs/prompts/animation.yaml:9,38-40]()

### Inference Configuration Reference

This parameter links to the detailed inference configuration:

```yaml
inference_config: "configs/inference/inference.yaml"
```

Sources: [configs/prompts/animation.yaml:30]()

## Inference Configuration File

The inference configuration file (`inference.yaml`) contains technical parameters controlling the underlying diffusion model and temporal attention mechanisms.

```mermaid
graph LR
    subgraph "inference.yaml"
        UA["unet_additional_kwargs"] --> MM["Motion Module<br>Parameters"]
        UA --> TA["Temporal<br>Attention<br>Parameters"]
        NS["noise_scheduler_kwargs"] --> DP["Diffusion<br>Process<br>Parameters"]
    end
```

Sources: [configs/inference/inference.yaml]()

### UNet and Motion Module Parameters

The UNet parameters control the neural network architecture used for diffusion:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `unet_use_cross_frame_attention` | Enable cross-frame attention | false |
| `unet_use_temporal_attention` | Enable temporal attention | false |
| `use_motion_module` | Use motion module for temporal consistency | true |
| `motion_module_resolutions` | Resolutions at which to apply motion module | [1, 2, 4, 8] |
| `motion_module_mid_block` | Apply motion module to middle block | false |
| `motion_module_decoder_only` | Only apply to decoder | false |
| `motion_module_type` | Type of motion module | "Vanilla" |

Sources: [configs/inference/inference.yaml:1-12]()

### Temporal Attention Parameters

These parameters configure the temporal attention mechanism:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_attention_heads` | Number of attention heads | 8 |
| `num_transformer_block` | Number of transformer blocks | 1 |
| `attention_block_types` | Types of attention blocks | ["Temporal_Self", "Temporal_Self"] |
| `temporal_position_encoding` | Use temporal position encoding | true |
| `temporal_position_encoding_max_len` | Maximum length for position encoding | 24 |
| `temporal_attention_dim_div` | Dimension divisor for attention | 1 |

Sources: [configs/inference/inference.yaml:13-21]()

### Noise Scheduler Parameters

The noise scheduler parameters control the diffusion process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta_start` | Starting beta value | 0.00085 |
| `beta_end` | Ending beta value | 0.012 |
| `beta_schedule` | Schedule type for beta values | "linear" |

Sources: [configs/inference/inference.yaml:23-26]()

## Configuration Impact on Animation Pipeline

The following diagram illustrates how configuration parameters influence different components of the animation generation pipeline:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        AC["animation.yaml"]
        IC["inference.yaml"]
    end
    
    subgraph "Model Components"
        SD["StableDiffusionModel"]
        VAE["VAE_Module"]
        CN["DensePoseControlNet"]
        AE["AppearanceEncoder"]
        MM["MotionModule"]
    end
    
    subgraph "Animation Pipeline"
        IP["InputProcessing"]
        DF["DiffusionProcess"]
        TP["TemporalProcessing"]
        OP["OutputGeneration"]
    end
    
    AC -->|"pretrained_model_path"| SD
    AC -->|"pretrained_vae_path"| VAE
    AC -->|"pretrained_controlnet_path"| CN
    AC -->|"pretrained_appearance_encoder_path"| AE
    AC -->|"motion_module"| MM
    
    AC -->|"source_image, video_path"| IP
    AC -->|"steps, guidance_scale"| DF
    AC -->|"L, S, I, offset"| TP
    
    IC -->|"unet_additional_kwargs"| DF
    IC -->|"motion_module_kwargs"| TP
    IC -->|"noise_scheduler_kwargs"| DF
    
    AC -->|"size, savename"| OP
```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Common Configuration Scenarios

### Basic Animation Generation

For standard animation generation, you'll primarily need to modify:

1. Input paths in `animation.yaml`:
   ```yaml
   source_image:
     - "path/to/your/source_image.png"
   video_path:
     - "path/to/your/densepose_video.mp4"
   ```

2. Basic animation parameters:
   ```yaml
   size: 512      # Output resolution
   steps: 25      # More steps = higher quality but slower
   seed: [42]     # Change for different variations
   ```

### Quality vs. Performance Tuning

To balance animation quality and generation speed:

1. **Higher Quality (slower):**
   ```yaml
   steps: 50              # Increase steps
   guidance_scale: 9.0    # Increase guidance scale
   ```

2. **Faster Generation (lower quality):**
   ```yaml
   steps: 15              # Decrease steps
   size: 256              # Decrease resolution
   ```

### Advanced Temporal Control

For more control over the temporal aspects:

1. To process fewer frames or skip frames:
   ```yaml
   L: 8       # Process only 8 frames
   S: 2       # Use every other frame
   I: 10      # Start from frame 10
   ```

2. To adjust temporal consistency via `inference.yaml`:
   ```yaml
   motion_module_kwargs:
     num_attention_heads: 12
     temporal_position_encoding_max_len: 32
   ```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Configuration File Relationship

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line<br>Interface"]
        Web["Web Interface<br>(Gradio)"]
    end
    
    subgraph "Configuration Files"
        AC["animation.yaml"]
        IC["inference.yaml"]
    end
    
    CLI -->|"loads"| AC
    Web -->|"loads/modifies"| AC
    AC -->|"references"| IC
    
    subgraph "AnimationPipeline"
        AP["AnimationPipeline class"]
        DS["Diffusion Scheduler"]
        MC["Motion Control"]
        TE["Temporal Engine"]
    end
    
    AC -->|"configures"| AP
    IC -->|"configures"| DS
    IC -->|"configures"| TE
```

Sources: [configs/prompts/animation.yaml:30](), [configs/inference/inference.yaml]()

## Configuration Best Practices

1. **Model Paths**: Ensure all model paths are correct before running animations

2. **Source Material Quality**:
   - Source images should be clear, well-lit, and ideally with a simple background
   - DensePose videos should have clear, well-defined human motion

3. **Parameter Tuning**:
   - Start with default parameters and adjust incrementally
   - When changing temporal parameters, make small adjustments to maintain stability
   - Save configurations that work well for future reference

4. **Resource Considerations**:
   - Higher resolution (size) and more steps require more GPU memory
   - Processing more frames (larger L) increases memory usage and generation time
   - For longer videos, consider processing in segments

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

---

