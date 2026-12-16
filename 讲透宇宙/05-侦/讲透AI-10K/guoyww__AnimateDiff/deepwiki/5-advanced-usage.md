<!-- source: DeepWiki mcp.deepwiki.com · repo guoyww/AnimateDiff · page 5 Advanced Usage · fetched 2026-11-19 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [__assets__/demos/scribble/scribble_2_readme.png](__assets__/demos/scribble/scribble_2_readme.png)
- [__assets__/docs/animatediff.md](__assets__/docs/animatediff.md)
- [__assets__/docs/gallery.md](__assets__/docs/gallery.md)
- [__assets__/figs/adapter_explain.png](__assets__/figs/adapter_explain.png)

</details>



This document covers advanced techniques and customizations for AnimateDiff beyond basic animation generation. Here you'll find guidance on specialized motion control, integration with custom models, and advanced configuration options. For basic usage information, see [Using AnimateDiff](#4), and for command-line interface details, see [Command Line Interface](#4.1).

## Motion Control with MotionLoRA

MotionLoRA adapters provide specialized control over animation motion patterns. These lightweight (approximately 74MB) models modify the behavior of the motion module to create specific camera movements.

### Available MotionLoRA Adapters

AnimateDiff v2 comes with eight basic camera movement MotionLoRA adapters:

| Motion Pattern | Model File | Effect |
|----------------|------------|--------|
| Zoom In | v2_lora_ZoomIn.ckpt | Camera gradually zooms in on the subject |
| Zoom Out | v2_lora_ZoomOut.ckpt | Camera gradually pulls away from the subject |
| Pan Left | v2_lora_PanLeft.ckpt | Camera pans horizontally from right to left |
| Pan Right | v2_lora_PanRight.ckpt | Camera pans horizontally from left to right |
| Tilt Up | v2_lora_TiltUp.ckpt | Camera tilts upward |
| Tilt Down | v2_lora_TiltDown.ckpt | Camera tilts downward |
| Rolling Clockwise | v2_lora_RollingClockwise.ckpt | Camera rotates in clockwise direction |
| Rolling Anticlockwise | v2_lora_RollingAnticlockwise.ckpt | Camera rotates in counter-clockwise direction |

Sources: README.md

### MotionLoRA Implementation Architecture

```mermaid
flowchart TD
    subgraph "Motion Control System"
        AP["Animation Pipeline"]
        MM["Motion Module"]
        ML["MotionLoRA Adapter"]
        PP["Prompt Processing"]
        
        AP --> MM
        MM --> ML
        PP --> AP
    end
    
    subgraph "Configuration"
        CF["YAML Config File"]
        MP["Motion Parameters"]
        
        CF --> MP
        MP --> ML
    end
    
    subgraph "Generation Process"
        AP --> DN["Denoising Loop"]
        DN --> RM["Residual Motion"]
        RM --> FN["Final Animation"]
    end
```

Sources: README.md

### Using MotionLoRA

To use a MotionLoRA adapter, specify it in your configuration file under the `motion_lora` section:

```yaml
motion_lora:
  path: "./models/v2_lora_ZoomIn.ckpt"
  scale: 1.0  # Controls the strength of the motion effect
```

You can run the generation with this command:

```bash
python -m scripts.animate --config configs/prompts/2_motionlora/2_motionlora_RealisticVision.yaml
```

The configuration file for MotionLoRA should include:
- Path to the MotionLoRA adapter
- Scale parameter to control motion intensity
- Model path, prompt, and other standard parameters

Sources: README.md

### Advanced MotionLoRA Usage

For more complex motion effects, you can:

1. **Combine multiple MotionLoRA adapters** by applying them sequentially
2. **Adjust the scale parameter** to control motion intensity
3. **Create custom MotionLoRA adapters** by training on specific motion patterns

The MotionLoRA adapters interact with the temporal transformers inside the motion modules to influence how the animation progresses over frames.

Sources: README.md

## Custom Models Integration

AnimateDiff can work with a variety of custom models, including community-created DreamBooth models and LoRA adapters. This allows you to generate animations with specific styles, characters, or visual characteristics.

### Model Integration Architecture

```mermaid
flowchart TD
    subgraph "AnimateDiff Pipeline"
        AP["Animation Pipeline"]
        MM["Motion Module"]
        CLS["Conditioning Layers"]
    end
    
    subgraph "Custom Models"
        DB["DreamBooth Model"]
        LA["LoRA Adapter"]
        CM["Community SD Model"]
    end
    
    subgraph "Integration Points"
        CUI["UNet Integration"]
        CDH["Diffusion Handler"]
        CPE["Prompt Encoder"]
    end
    
    AP --> CLS
    CLS --> CUI
    MM --> CUI
    
    DB --> CUI
    LA --> CUI
    CM --> CUI
    
    CUI --> CDH
    CPE --> CDH
    CDH --> AP
```

Sources: README.md

### Integrating DreamBooth Models

DreamBooth models are fine-tuned Stable Diffusion models that have been trained on specific subjects or styles. To use a DreamBooth model with AnimateDiff:

1. Place your DreamBooth model in the `models/DreamBooth` directory
2. In your configuration file, specify the model path:

```yaml
model:
  path: "models/DreamBooth/my_dreambooth_model.safetensors"
```

For best results with DreamBooth models:
- Use the same trigger words/prompts that the model was trained with
- Consider adjusting the `guidance_scale` parameter
- Test with different motion modules to find the best combination

Sources: README.md

### Using LoRA Adapters

LoRA (Low-Rank Adaptation) adapters are lightweight models that modify the behavior of a base model. AnimateDiff supports LoRA adapters for the image generation component:

1. Place your LoRA adapter in the `models/Lora` directory
2. In your configuration file, specify the LoRA configuration:

```yaml
lora:
  path: "models/Lora/my_lora_adapter.safetensors"
  scale: 0.8  # Controls the intensity of the LoRA effect
```

You can also use multiple LoRA adapters simultaneously:

```yaml
lora:
  - path: "models/Lora/style_lora.safetensors"
    scale: 0.7
  - path: "models/Lora/character_lora.safetensors"
    scale: 0.9
```

Sources: README.md

### Community Model Examples

AnimateDiff is compatible with many popular community models. The repository includes example configurations for several well-known models:

| Model | Example Config |
|-------|---------------|
| ToonYou | configs/prompts/1_animate/1_3_animate_ToonYou.yaml |
| Realistic Vision V2.0 | configs/prompts/1_animate/1_1_animate_RealisticVision.yaml |
| FilmVelvia | configs/prompts/1_animate/1_2_animate_FilmVelvia.yaml |
| MajicMix | configs/prompts/1_animate/1_4_animate_MajicMix.yaml |
| RcnzCartoon | configs/prompts/1_animate/1_5_animate_RcnzCartoon.yaml |
| Lyriel | configs/prompts/1_animate/1_6_animate_Lyriel.yaml |
| Tusun | configs/prompts/1_animate/1_7_animate_Tusun.yaml |

Sources: README.md

## Advanced Control with SparseCtrl

SparseCtrl (Sparse Control) allows for spatial control over generated animations using sparse inputs such as RGB images or sketches. This feature gives you greater control over the content and layout of your animations.

### SparseCtrl Architecture

```mermaid
flowchart TD
    subgraph "SparseCtrl System"
        SPS["SparseControlNet"]
        RGB["RGB Image Control"]
        SKT["Sketch Control"]
        RSC["Residual Connections"]
    end
    
    subgraph "UNet Components"
        DB["Down Blocks"]
        MB["Mid Block"]
    end
    
    subgraph "Control Flow"
        CI["Control Images"]
        CP["Control Points"]
        AP["Animation Pipeline"]
    end
    
    CI --> RGB
    CP --> SKT
    
    RGB --> SPS
    SKT --> SPS
    
    SPS --> RSC
    RSC --> DB
    RSC --> MB
    
    AP --> SPS
```

Sources: README.md

### Using RGB Image Control

RGB image control allows you to use reference images to guide the spatial layout and content of your animation:

1. Prepare your control image(s) in RGB format
2. In your configuration file, specify the SparseCtrl configuration:

```yaml
sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/image1.png"
    - "inputs/control_images/image2.png"  # Optional: multiple control images
  scale: 1.0  # Controls the influence of the control images
```

You can run the generation with:

```bash
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_2_sparsectrl_rgb_RealisticVision.yaml
```

Sources: README.md

### Using Sketch Control

Sketch control uses line drawings or sketches to guide the structure of your animation:

1. Prepare your sketch input(s)
2. In your configuration file, specify the SparseCtrl configuration:

```yaml
sparsectrl:
  mode: "sketch"
  control_images:
    - "inputs/control_sketches/sketch1.png"
  scale: 1.0  # Controls the influence of the sketch
```

You can run the generation with:

```bash
python -m scripts.animate --config configs/prompts/3_sparsectrl/3_3_sparsectrl_sketch_RealisticVision.yaml
```

Sources: README.md

### Advanced SparseCtrl Options

SparseCtrl offers additional configuration options for fine-grained control:

| Parameter | Description |
|-----------|-------------|
| `mode` | Control mode: "rgb" or "sketch" |
| `control_images` | List of paths to control images |
| `scale` | Overall strength of control (0.0-1.0) |
| `control_tensor_cpu` | Whether to keep control tensors on CPU (boolean) |
| `base_width` | Base width for resizing control images |
| `base_height` | Base height for resizing control images |

For image-to-video conversion with high fidelity to the input image:

```yaml
sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/reference.png"
  scale: 1.0
  cross_frame_attention: true  # Enhances temporal consistency
```

Sources: README.md

## Domain Adapter for Style Control

AnimateDiff v3 introduces Domain Adapter LoRA for more flexible control over the animation style. This component helps alleviate negative effects from training data and improves the quality of animations.

### Using Domain Adapter

To use the Domain Adapter:

```yaml
domain_adapter:
  path: "./models/v3_sd15_adapter.ckpt"
  scale: 1.0  # Controls the strength of the adapter effect
```

The Domain Adapter can be combined with MotionLoRA and SparseCtrl for comprehensive control over your animations:

```yaml
motion_module:
  path: "./models/v3_sd15_mm.ckpt"

domain_adapter:
  path: "./models/v3_sd15_adapter.ckpt"
  scale: 0.8

motion_lora:
  path: "./models/v2_lora_ZoomOut.ckpt"
  scale: 0.6

sparsectrl:
  mode: "rgb"
  control_images:
    - "inputs/control_images/reference.png"
  scale: 0.9
```

Sources: README.md

## Advanced Configuration Options

AnimateDiff provides numerous configuration options for fine-tuning your animation generation.

### Animation Parameters

| Parameter | Description | Common Values |
|-----------|-------------|---------------|
| `seed` | Random seed for generation | Any integer (e.g., 42) |
| `steps` | Number of denoising steps | 25-50 |
| `guidance_scale` | Controls how closely to follow the text prompt | 7.0-15.0 |
| `width` | Width of the generated animation | 512, 768 |
| `height` | Height of the generated animation | 512, 768 |
| `num_frames` | Number of frames to generate | 16-24 |
| `sample_method` | Diffusion sampling method | "ddim", "euler_a", "euler" |

Example of a complete configuration with advanced parameters:

```yaml
model:
  path: "models/DreamBooth/custom_model.safetensors"

motion_module:
  path: "models/v3_sd15_mm.ckpt"

motion_lora:
  path: "models/v2_lora_ZoomIn.ckpt"
  scale: 0.8

inference:
  seed: 42
  steps: 30
  guidance_scale: 8.5
  width: 512
  height: 512
  num_frames: 16
  sample_method: "euler_a"

prompt: "A beautiful sunset over a calm ocean, highly detailed"
n_prompt: "blurry, bad quality, low resolution"
```

Sources: README.md

### Batch Processing

To generate multiple animations in a single run, you can use batch processing:

```yaml
prompts:
  - "A beautiful sunset over a calm ocean, highly detailed"
  - "A snowy mountain landscape with pine trees, 4k"
  - "A futuristic cityscape with flying cars, cinematic lighting"

inference:
  batch_size: 3  # Generate all prompts in one batch
  steps: 30
  guidance_scale: 8.5
```

Sources: README.md

## Compatibility with SDXL

AnimateDiff provides beta support for Stable Diffusion XL models through the `sdxl-beta` branch. SDXL support allows for higher-resolution animations (1024×1024) with improved quality.

To use SDXL models:

1. Switch to the SDXL branch: `git checkout sdxl-beta`
2. Use the SDXL motion module: `mm_sdxl_v10_beta.ckpt`
3. Configure your YAML file for SDXL compatibility

Example SDXL configuration:

```yaml
model:
  path: "path/to/sdxl_model.safetensors"

motion_module:
  path: "models/mm_sdxl_v10_beta.ckpt"

inference:
  width: 1024
  height: 1024
  steps: 30
  guidance_scale: 7.5
```

Sources: README.md

## Performance Optimization

For better performance when generating animations, consider these optimizations:

1. **GPU Memory Usage**: Adjust the `width`, `height`, and `num_frames` parameters to fit your GPU memory
2. **Computation Speed**: Reduce `steps` to speed up generation (at the cost of some quality)
3. **Quality vs. Speed**: Use "euler_a" sampler for a good balance between quality and speed
4. **Batch Processing**: Generate multiple animations in parallel with `batch_size` if you have sufficient GPU memory

Sources: README.md

## Combining Advanced Features

AnimateDiff's advanced features can be combined for greater creative control. Here's a diagram showing how these components interact:

```mermaid
flowchart TD
    subgraph "User Input"
        CYF["Config YAML File"]
        TXT["Text Prompt"]
        CTI["Control Images/Sketches"]
    end
    
    subgraph "Advanced Features"
        subgraph "Motion Control"
            MM["Motion Module"]
            ML["MotionLoRA"]
        end
        
        subgraph "Style Control"
            DA["Domain Adapter"]
            LR["LoRA Adapters"]
            DB["DreamBooth Model"]
        end
        
        subgraph "Spatial Control"
            SC["SparseCtrl"]
        end
    end
    
    subgraph "Animation Pipeline"
        AP["Animation Pipeline"]
        DN["Diffusion Process"]
        VD["VAE Decoder"]
        FV["Final Video"]
    end
    
    CYF --> MM
    CYF --> ML
    CYF --> DA
    CYF --> LR
    CYF --> DB
    CYF --> SC
    
    TXT --> AP
    CTI --> SC
    
    MM --> AP
    ML --> MM
    DA --> AP
    LR --> AP
    DB --> AP
    SC --> AP
    
    AP --> DN
    DN --> VD
    VD --> FV
```

Sources: README.md

By combining these advanced features, you can create highly customized animations that match your creative vision. Experiment with different combinations of models, MotionLoRA adapters, and control inputs to discover unique results.

---

