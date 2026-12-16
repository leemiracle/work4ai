<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 3 Usage Guide · fetched 2026-11-19 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/txt2img.py](scripts/txt2img.py)

</details>



This guide provides comprehensive instructions for using Stable Diffusion's image generation capabilities. It covers the main usage patterns, command-line options, and practical examples to help you generate and modify images using text prompts. For installation instructions, see [Installation and Setup](#2).

## Key Features

Stable Diffusion offers two primary functions:

1. **Text-to-Image Generation**: Convert text descriptions into images
2. **Image-to-Image Modification**: Transform existing images based on text instructions

The following diagram illustrates the basic usage workflow:

```mermaid
flowchart TD
    subgraph "User Input"
        A["Text Prompt"] -->|txt2img.py| C["Text-to-Image Pipeline"]
        B["Input Image + Text Prompt"] -->|img2img.py| D["Image-to-Image Pipeline"]
    end
    
    subgraph "Internal Process"
        C --> E["Model Initialization"]
        D --> E
        E --> F["Sampler Selection"]
        F --> G["Image Generation"]
        G --> H["Safety Checking"]
        H --> I["Watermarking"]
    end
    
    subgraph "Output"
        I --> J["Generated Images"]
    end
```

Sources: [README.md:80-101](). [scripts/txt2img.py:98-348]().

## Basic Usage Patterns

### Text-to-Image Generation

The basic command for generating images from text:

```
python scripts/txt2img.py --prompt "your text description" [options]
```

Example:

```
python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse" --plms
```

This generates images matching your text description using the PLMS sampler with default settings.

For more detailed information, see [Text-to-Image Generation](#3.1).

Sources: [README.md:100-103](), [scripts/txt2img.py:98-140]().

### Image-to-Image Modification

To modify an existing image:

```
python scripts/img2img.py --prompt "your text description" --init-img path/to/image.jpg --strength 0.8 [options]
```

The `strength` parameter (0.0-1.0) controls how much the original image is altered. Values closer to 1.0 allow more creativity but deviate further from the original.

For more detailed information, see [Image-to-Image Modification](#3.2).

Sources: [README.md:169-190]().

## Model Components and Data Flow

The following diagram shows how your inputs are processed through the system:

```mermaid
flowchart LR
    A["Text Prompt"] --> B["CLIP Text Encoder"]
    B --> C["Text Embeddings"]
    C --> E["UNet Denoising"]

    F["Random Noise/Image Latent"] --> E
    
    subgraph "Denoising Process"
        E -->|"Sampling Loop"| G["Denoised Latents"]
        H["Sampling Parameters<br>- steps<br>- guidance scale<br>- eta<br>- sampler type"] --> E
    end
    
    G --> I["Autoencoder Decoder"]
    I --> J["Raw Output Image"]
    J --> K["Safety Checker"]
    K --> L["Watermarker"]
    L --> M["Final Image"]
```

Sources: [scripts/txt2img.py:246-317]().

## Command-Line Arguments

The scripts support numerous arguments to customize generation. Here are the key parameters:

| Parameter | Description | Default | Example Usage |
|-----------|-------------|---------|--------------|
| `--prompt` | Text description of the desired image | - | `--prompt "sunset over mountains"` |
| `--ddim_steps` | Number of sampling steps | 50 | `--ddim_steps 100` |
| `--scale` | Guidance scale (higher = more prompt adherence) | 7.5 | `--scale 10` |
| `--H` | Image height | 512 | `--H 768` |
| `--W` | Image width | 512 | `--W 768` |
| `--seed` | Random seed for reproducibility | 42 | `--seed 123` |
| `--n_samples` | Batch size (images per prompt) | 3 | `--n_samples 6` |
| `--n_iter` | Number of batches to generate | 2 | `--n_iter 4` |
| `--plms` | Use PLMS sampler | False | `--plms` |
| `--dpm_solver` | Use DPM-Solver sampler | False | `--dpm_solver` |
| `--fixed_code` | Use same starting noise across samples | False | `--fixed_code` |
| `--outdir` | Output directory | outputs/txt2img-samples | `--outdir my_images` |

For a complete list of arguments, see [Command-Line Arguments and Options](#3.3).

Sources: [scripts/txt2img.py:99-234]().

## Sampling Methods

Stable Diffusion offers three sampling strategies, each with different characteristics:

```mermaid
flowchart LR
    subgraph "Available Samplers"
        A["DDIMSampler"] --- B["Default<br>- Balanced speed/quality<br>- Deterministic with eta=0"]
        C["PLMSSampler"] --- D["Higher quality<br>- Better for complex scenes<br>- Uses pseudo linear multistep"]
        E["DPMSolverSampler"] --- F["Fast convergence<br>- Fewer steps needed<br>- Good for high-resolution"]
    end
```

To select a sampler, use:
- `--plms` for the PLMS sampler
- `--dpm_solver` for the DPM-Solver sampler
- No flag uses the default DDIM sampler

Sources: [scripts/txt2img.py:251-256](), [ldm/models/diffusion/ddim.py](), [ldm/models/diffusion/plms.py](), [ldm/models/diffusion/dpm_solver]().

## Configuration and Code Flow

The following diagram illustrates how the code components interact during image generation:

```mermaid
sequenceDiagram
    participant User
    participant txt2img.py as "txt2img.py"
    participant Model as "StableDiffusionModel"
    participant Sampler as "DDIMSampler/PLMSSampler"
    participant SafetyChecker as "Safety Checker"
    participant Watermark as "Watermarker"
    
    User->>txt2img.py: Run with parameters
    txt2img.py->>Model: load_model_from_config()
    Model-->>txt2img.py: Loaded model
    
    txt2img.py->>Sampler: Initialize sampler
    
    txt2img.py->>Model: get_learned_conditioning(prompt)
    Model-->>txt2img.py: Text embeddings
    
    txt2img.py->>Sampler: sample(conditioning, steps, etc.)
    Sampler-->>txt2img.py: Latent samples
    
    txt2img.py->>Model: decode_first_stage(samples)
    Model-->>txt2img.py: Raw RGB images
    
    txt2img.py->>SafetyChecker: check_safety(images)
    SafetyChecker-->>txt2img.py: Checked images
    
    txt2img.py->>Watermark: put_watermark(images)
    Watermark-->>txt2img.py: Watermarked images
    
    txt2img.py->>User: Save output images
```

Sources: [scripts/txt2img.py:98-348]().

## Practical Examples

### Basic Image Generation

```
python scripts/txt2img.py --prompt "a fantasy landscape with mountains and a castle" --ddim_steps 50 --scale 7.5 --n_samples 4
```

This generates 4 images of a fantasy landscape, using the default DDIM sampler with 50 steps and a guidance scale of 7.5.

### High Quality Generation

```
python scripts/txt2img.py --prompt "detailed portrait of a viking, highly detailed, cinematic lighting" --plms --ddim_steps 100 --scale 10
```

This uses the PLMS sampler with 100 steps and a higher guidance scale for more detailed results.

### Larger Images

```
python scripts/txt2img.py --prompt "futuristic cityscape at night" --H 768 --W 768 --ddim_steps 70 --n_samples 2
```

This generates larger 768x768 images instead of the default 512x512.

### Batch Generation from File

```
python scripts/txt2img.py --from-file prompts.txt --n_samples 1 --n_iter 1
```

This reads prompts from a text file (one prompt per line) and generates one image per prompt.

Sources: [README.md:100-140](), [scripts/txt2img.py:268-277]().

## Advanced Features

### Working with Seeds

Using a specific seed ensures reproducible results:

```
python scripts/txt2img.py --prompt "cyberpunk street scene" --seed 42
```

To generate variations of the same concept, keep the seed but vary other parameters.

### Image-to-Image Strength Control

The `strength` parameter in image-to-image controls how much the original image is transformed:

- Low values (0.2-0.4): Subtle changes, maintains original composition
- Medium values (0.5-0.7): Moderate transformation
- High values (0.8-1.0): Significant changes, potentially new composition

Sources: [README.md:176-179]().

### Safety Features

Stable Diffusion includes two safety mechanisms:

1. **Safety Checker**: Automatically filters potentially unsafe content
2. **Invisible Watermarking**: Adds an invisible watermark to all generated images

These features are enabled by default and help ensure responsible use of the model.

Sources: [scripts/txt2img.py:87-95](), [scripts/txt2img.py:261-264](), [scripts/txt2img.py:317-326]().

## Troubleshooting Common Issues

### GPU Memory Issues

If you encounter GPU out-of-memory errors:
- Reduce image dimensions (`--H` and `--W`)
- Reduce batch size (`--n_samples`)
- Consider using half-precision (`--precision autocast`)

### Slow Generation

If image generation is too slow:
- Use fewer steps (`--ddim_steps 30`)
- Try the DPM-Solver sampler (`--dpm_solver`)
- Generate smaller images and upscale them afterward

For more detailed information on specific use cases, please refer to the specialized guide sections: [Text-to-Image Generation](#3.1), [Image-to-Image Modification](#3.2), and [Command-Line Arguments and Options](#3.3).

---

