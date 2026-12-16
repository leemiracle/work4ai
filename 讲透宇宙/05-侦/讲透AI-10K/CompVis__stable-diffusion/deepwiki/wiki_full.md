# Page: Stable Diffusion Overview

# Stable Diffusion Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [assets/modelfigure.png](assets/modelfigure.png)
- [assets/results.gif](assets/results.gif)

</details>



## Purpose and Scope

This document provides a high-level overview of the Stable Diffusion repository, explaining its purpose, capabilities, and architecture. It serves as an entry point for understanding the system design, components, and how they interact to generate images from text prompts.

For detailed installation instructions, see [Installation and Setup](#2). For usage examples, see [Usage Guide](#3). For technical details on the underlying model architecture, see [Model Architecture](#4).

Sources: [README.md:14-20]()), [Stable_Diffusion_v1_Model_Card.md:9-10]())

## What is Stable Diffusion?

Stable Diffusion is a latent text-to-image diffusion model developed by CompVis in collaboration with Stability AI and Runway. It generates high-quality images from text descriptions by performing the diffusion process in a compressed latent space rather than pixel space, making it more computationally efficient than previous approaches while maintaining high-fidelity outputs.

Key characteristics:
- Operates in a compressed latent space with 8x downsampling factor
- Uses a frozen CLIP ViT-L/14 text encoder to condition the model on text prompts
- Features an 860M parameter UNet backbone for the diffusion process
- Runs on consumer hardware with at least 10GB VRAM
- Supports both text-to-image generation and image-to-image modification

Sources: [README.md:14-20](), [README.md:41-50](), [Stable_Diffusion_v1_Model_Card.md:4-10]())

## High-Level Architecture

### Overall System Architecture

```mermaid
graph TD
    User([User]) -->|"Text Prompt"| Scripts
    
    subgraph "Entry Points"
        Scripts["txt2img.py/img2img.py"]
    end
    
    subgraph "Core Components"
        Scripts -->|"Loads"| LDM["LatentDiffusion (ldm/models/diffusion/ddpm.py)"]
        LDM --> TextEncoder["FrozenCLIPEmbedder (ldm/modules/encoders/modules.py)"]
        LDM --> UNetModel["UNetModel (ldm/modules/diffusionmodules/model.py)"]
        LDM --> AutoencoderKL["AutoencoderKL (ldm/models/autoencoder.py)"]
        LDM --> Sampler["Sampler Classes"]
        Scripts --> SafetyChecker["SafetyChecker"]
        Scripts --> Watermarker["InvisibleWatermark"]
    end
    
    subgraph "Sampling Strategies"
        Sampler --> DDIM["DDIMSampler (ldm/models/diffusion/ddim.py)"]
        Sampler --> PLMS["PLMSSampler (ldm/models/diffusion/plms.py)"]
        Sampler --> DPMSolver["DPMSolverSampler (ldm/models/diffusion/dpm_solver/)"]
    end
    
    Scripts -->|"Outputs"| Image["Generated Images"]
```

This diagram shows the main components of Stable Diffusion. Users interact with the system through script interfaces like `txt2img.py` and `img2img.py`. These scripts load the `LatentDiffusion` model, which orchestrates the generation process using the text encoder, UNet model, autoencoder, and samplers. The generated images may pass through safety checking and watermarking before being output.

Sources: [README.md:76-80](), [README.md:85-92]())

### Latent Diffusion Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        TextPrompt["Text Prompt"] --> TextEncoder["CLIP Text Encoder (FrozenCLIPEmbedder)"]
        Image["Input Image (for img2img)"] --> ImageEncoder["Encoder (AutoencoderKL)"]
    end
    
    subgraph "Latent Space Operations"
        TextEncoder -->|"Text Embeddings (c)"| CrossAttn["Cross-Attention in UNet"]
        ImageEncoder -->|"Latent Representation (z)"| LatentDiffusion["Latent Diffusion Process"]
        Noise["Random Noise"] --> LatentDiffusion
        CrossAttn --> LatentDiffusion
        LatentDiffusion -->|"Denoised Latent"| Decoder["Decoder (AutoencoderKL)"]
    end
    
    subgraph "Output Processing"
        Decoder --> GeneratedImage["Generated Image"]
        GeneratedImage --> SafetyChecker["Safety Checker"]
        SafetyChecker --> Watermarker["Invisible Watermarker"]
        Watermarker --> FinalOutput["Final Output"]
    end
```

This diagram illustrates the data flow through the Stable Diffusion pipeline. Text prompts are encoded into embeddings that condition the diffusion process through cross-attention. For image-to-image generation, the input image is encoded into a latent representation. The diffusion process operates in this latent space, gradually denoising a random noise tensor into a meaningful latent representation, which is then decoded into an image.

Sources: [README.md:79-80](), [README.md:169-174]())

## Core Model Components

### Class Hierarchy

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +p_sample_loop()
        +q_sample()
        +p_losses()
    }
    
    class LatentDiffusion {
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +p_sample_loop()
        +sample()
    }
    
    class Sampler {
        +sample()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    class DPMSolverSampler {
        +sample()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    Sampler <|-- DDIMSampler
    Sampler <|-- PLMSSampler
    Sampler <|-- DPMSolverSampler
    
    LatentDiffusion ..> DDIMSampler: uses
    LatentDiffusion ..> PLMSSampler: uses
    LatentDiffusion ..> DPMSolverSampler: uses
```

This class diagram shows the inheritance relationships between core model components. The base `DDPM` (Denoising Diffusion Probabilistic Models) class extends PyTorch Lightning's module system. `LatentDiffusion` extends `DDPM` to operate in a compressed latent space. Various sampler implementations provide different strategies for the generation process.

Sources: [README.md:194-197]())

### Key Components in Detail

#### Text Encoder (CLIP)
The text encoder transforms text prompts into embeddings that condition the generation process. Stable Diffusion uses a frozen CLIP ViT-L/14 text encoder that has 123M parameters. This component is implemented as `FrozenCLIPEmbedder` in the codebase.

#### UNet Backbone
The UNet is the core component that performs the actual denoising diffusion process. It has 860M parameters and features residual blocks, self-attention, and cross-attention mechanisms. Text conditioning is incorporated via cross-attention, allowing the model to generate images based on text descriptions.

#### Autoencoder (VAE)
The autoencoder compresses images to and from the latent space where diffusion occurs. It uses a relative downsampling factor of 8, mapping images of shape H×W×3 to latents of shape H/8×W/8×4. This compression is key to Stable Diffusion's efficiency compared to pixel-space diffusion models.

#### Samplers
Stable Diffusion implements multiple sampling strategies:

1. **DDIM (Denoising Diffusion Implicit Models)**: Enables deterministic sampling with fewer steps
2. **PLMS (Pseudo Linear Multistep)**: Katherine Crowson's implementation for improved sampling efficiency
3. **DPM-Solver**: A fast ODE-based sampler for high-quality results with fewer steps

#### Latent Diffusion Model
The `LatentDiffusion` class is the central orchestrator that brings all components together. It handles:
- Encoding inputs to latent space
- Managing the conditioning process
- Running the diffusion process
- Decoding results back to pixel space

Sources: [README.md:18-20](), [README.md:41-49](), [Stable_Diffusion_v1_Model_Card.md:91-97]())

## Usage Modes

Stable Diffusion supports two primary modes of operation:

### Text-to-Image Generation
Generate images directly from text descriptions:

```
python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse" --plms
```

This mode starts with random noise and progressively denoises it into an image that matches the text prompt.

### Image-to-Image Modification
Modify existing images based on text prompts:

```
python scripts/img2img.py --prompt "A fantasy landscape, trending on artstation" --init-img <path-to-img.jpg> --strength 0.8
```

The `strength` parameter (between 0.0 and 1.0) controls how much the original image is altered. Values closer to 1.0 allow for more variation but preserve less of the original content. This mode is useful for style transfer, adding details, or transforming sketches into detailed artwork.

Sources: [README.md:75-104](), [README.md:169-191]())

## Model Versions

Stable Diffusion v1 comes in multiple checkpoint versions, each with different training characteristics:

| Version | Training Details | Characteristics |
|---------|------------------|-----------------|
| v1-1    | 237k steps at 256×256 on LAION-2B-en<br>194k steps at 512×512 on LAION high-resolution | Base model |
| v1-2    | Resumed from v1-1<br>515k steps at 512×512 on LAION-Aesthetics v2 5+ | Improved quality with aesthetic focus |
| v1-3    | Resumed from v1-2<br>195k steps with 10% classifier-free guidance dropout | Better prompt following |
| v1-4    | Resumed from v1-2<br>225k steps with 10% classifier-free guidance dropout | Most refined version |

Classifier-free guidance is a technique that improves how well the model follows text prompts by occasionally dropping the text conditioning during training.

Sources: [README.md:56-71](), [Stable_Diffusion_v1_Model_Card.md:98-106]())

## System File Organization

```mermaid
graph TD
    Root["Repository Root"] --> Scripts["scripts/"]
    Root --> LDM["ldm/"]
    Root --> Configs["configs/"]
    Root --> Models["models/"]
    Root --> Env["environment.yaml"]
    
    Scripts --> txt2img["txt2img.py"]
    Scripts --> img2img["img2img.py"]
    
    LDM --> LDMModels["models/"]
    LDM --> LDMModules["modules/"]
    
    LDMModels --> Diffusion["diffusion/"]
    LDMModels --> AutoencoderM["autoencoder.py"]
    
    Diffusion --> ddpm["ddpm.py (LatentDiffusion)"]
    Diffusion --> ddim["ddim.py (DDIMSampler)"]
    Diffusion --> plms["plms.py (PLMSSampler)"]
    Diffusion --> DPMSolver["dpm_solver/"]
    
    LDMModules --> DiffusionModules["diffusionmodules/"]
    LDMModules --> Encoders["encoders/"]
    
    DiffusionModules --> ModelPy["model.py (UNetModel)"]
    Encoders --> ModulesPy["modules.py (FrozenCLIPEmbedder)"]
    
    Configs --> LatentDiffusionConfigs["latent-diffusion/"]
```

This diagram shows the repository's file organization. The core code resides in the `ldm` (Latent Diffusion Models) package. Entry point scripts are in the `scripts` directory, and configuration files are in `configs`. The `models` directory is used for storing pre-trained model weights.

Sources: [README.md:22-30](), [README.md:93-97]())

## Safety Features

Stable Diffusion includes two primary safety mechanisms:

1. **Safety Checker Module**: A classifier that reduces the probability of generating explicit or harmful content. It scans generated images and can filter out those that may contain problematic material.

2. **Invisible Watermarking**: All generated images contain an invisible watermark that can help identify them as AI-generated. This helps with attribution and proper identification of synthetic media.

These safety features are integrated into the reference sampling scripts provided in the repository.

Sources: [README.md:86-91]())

## Limitations

While powerful, Stable Diffusion has several known limitations:

- Imperfect photorealism in some cases
- Cannot render legible text
- Limited compositionality (struggles with complex spatial relationships)
- May not generate faces and people correctly in all instances
- Trained primarily with English captions (limited performance with other languages)
- Reflects biases present in the training data

The model card contains further details about these limitations and intended usage.

Sources: [Stable_Diffusion_v1_Model_Card.md:58-81]())

## Getting Started

To quickly get started with Stable Diffusion:

1. Create and activate the conda environment:
   ```
   conda env create -f environment.yaml
   conda activate ldm
   ```

2. Link the model weights:
   ```
   mkdir -p models/ldm/stable-diffusion-v1/
   ln -s <path/to/model.ckpt> models/ldm/stable-diffusion-v1/model.ckpt
   ```

3. Run the text-to-image script:
   ```
   python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse" --plms
   ```

For more detailed setup instructions, see [Installation and Setup](#2).

Sources: [README.md:22-30](), [README.md:93-104]())

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [environment.yaml](environment.yaml)

</details>



This document provides step-by-step instructions for installing and setting up Stable Diffusion v1, a latent text-to-image diffusion model. It covers environment configuration, dependency installation, model weights acquisition, and initial verification steps. For information about using Stable Diffusion after installation, see [Usage Guide](#3).

## System Requirements

Before installation, ensure your system meets the following requirements:

| Component | Minimum Requirement |
|-----------|---------------------|
| GPU | NVIDIA GPU with at least 10GB VRAM |
| CUDA | CUDA 11.3 compatible drivers |
| Disk Space | 10GB+ (more for storing generated images) |
| RAM | 16GB recommended |
| Operating System | Linux, Windows (with WSL), or macOS |

Sources: [README.md:18-20]()

## Installation Process Overview

The installation process follows these main steps:

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Conda Environment Setup"]
    B --> C["Package Installation"]
    C --> D["Repository Setup"]
    D --> E["Model Weights Download"]
    E --> F["Directory Structure Setup"]
    F --> G["Installation Verification"]
```

## 1. Conda Environment Setup

Stable Diffusion requires a specific Python environment with several dependencies. The recommended approach is to use Conda for environment management.

### 1.1 Create a new Conda environment

```bash
conda env create -f environment.yaml
conda activate ldm
```

This creates and activates a Conda environment named `ldm` (Latent Diffusion Models) with all the necessary dependencies as specified in the environment.yaml file.

### 1.2 Update an existing environment

If you already have an environment from the [latent diffusion](https://github.com/CompVis/latent-diffusion) repository, you can update it with:

```bash
conda install pytorch torchvision -c pytorch
pip install transformers==4.19.2 diffusers invisible-watermark
pip install -e .
```

Sources: [README.md:22-38](), [environment.yaml:1-31]()

## 2. Dependencies

The project relies on several key packages and libraries:

```mermaid
graph TD
    subgraph "Core Dependencies"
        PyTorch["PyTorch 1.11.0"] --> SD["Stable Diffusion"]
        CUDA["CUDA Toolkit 11.3"] --> PyTorch
        TorchVision["TorchVision 0.12.0"] --> SD
        PyTorchLightning["PyTorch Lightning 1.4.2"] --> SD
    end
    
    subgraph "Model Components"
        Transformers["Transformers 4.19.2"] --> CLIP["CLIP Text Encoder"]
        CLIP --> SD
        Diffusers["Diffusers Library"] --> SD
        TamingTransformers["Taming Transformers"] --> Autoencoder["Autoencoder"]
        Autoencoder --> SD
    end
    
    subgraph "Utilities"
        InvisibleWatermark["Invisible Watermark"] --> Watermarking["Image Watermarking"]
        Watermarking --> SD
        Einops["Einops"] --> SD
        OmegaConf["OmegaConf"] --> Config["Configuration"]
        Config --> SD
    end
```

The key dependencies are:

1. **PyTorch & TorchVision** - Deep learning framework
2. **Transformers** - For CLIP text encoder
3. **Diffusers** - For diffusion model components
4. **Taming Transformers** - For the autoencoder
5. **Invisible Watermark** - For watermarking generated images
6. **CLIP** - For text conditioning

Sources: [environment.yaml:5-31]()

## 3. Model Weights

Stable Diffusion v1 operates using pre-trained model weights that must be downloaded separately.

### 3.1 Available Model Versions

The following checkpoints are available:

| Checkpoint | Description | Training Steps |
|------------|-------------|----------------|
| sd-v1-1.ckpt | Base model trained on laion2B-en and laion-high-resolution | 237k at 256×256, 194k at 512×512 |
| sd-v1-2.ckpt | Resumed from v1-1, trained on laion-aesthetics v2 5+ | 515k at 512×512 |
| sd-v1-3.ckpt | Resumed from v1-2, with 10% text-conditioning dropout | 195k at 512×512 |
| sd-v1-4.ckpt | Resumed from v1-2, with 10% text-conditioning dropout | 225k at 512×512 |

### 3.2 Obtaining the Weights

The model weights are available via [the CompVis organization at Hugging Face](https://huggingface.co/CompVis) under a specific license that restricts certain types of usage. These restrictions are detailed in the [License and Usage Restrictions](#7) page.

### 3.3 Setting Up Model Directory

After obtaining the weights, you need to place them in the correct location:

```bash
mkdir -p models/ldm/stable-diffusion-v1/
ln -s <path/to/model.ckpt> models/ldm/stable-diffusion-v1/model.ckpt
```

This creates the necessary directory structure and links the model checkpoint to the expected location.

Sources: [README.md:56-66](), [README.md:93-97]()

## 4. Directory Structure

After installation, your project directory should have the following structure:

```mermaid
graph TD
    Root["Repository Root"] --> Scripts["scripts/"]
    Root --> LDM["ldm/"]
    Root --> Configs["configs/"]
    Root --> Models["models/"]
    Models --> LDMModels["ldm/"]
    LDMModels --> StableDiffusion["stable-diffusion-v1/"]
    StableDiffusion --> ModelFile["model.ckpt"]
    
    Scripts --> txt2img["txt2img.py"]
    Scripts --> img2img["img2img.py"]
    
    subgraph "Entry Points"
        txt2img
        img2img
    end
    
    subgraph "Model Files"
        ModelFile
    end
```

This structure is crucial as the code references these specific paths when loading models and configurations.

Sources: [README.md:93-97]()

## 5. Initial Verification

After completing the installation process, you can verify that everything is set up correctly by running a simple text-to-image generation:

```bash
python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse" --plms
```

This command:
1. Loads the model from the path you configured
2. Runs the PLMS sampler with the default settings
3. Generates images based on the prompt
4. Saves the results to the `outputs/` directory

If this command runs successfully and generates images, your installation is working properly.

Sources: [README.md:98-101]()

## 6. Troubleshooting

Here are some common issues and their solutions:

| Issue | Possible Solution |
|-------|-------------------|
| CUDA out of memory error | Reduce batch size with `--n_samples` flag |
| Model not found | Verify the path to model.ckpt is correct |
| Missing dependencies | Run `pip install -r requirements.txt` again |
| Low-quality images | Try different sampling methods or increase step count with `--ddim_steps` |

## 7. Install with Diffusers Library (Alternative Method)

For users who prefer a simpler installation process, Stable Diffusion can also be used through the Hugging Face diffusers library:

```python
# Requires registration at Hugging Face and acceptance of model terms
from torch import autocast
from diffusers import StableDiffusionPipeline

pipe = StableDiffusionPipeline.from_pretrained(
    "CompVis/stable-diffusion-v1-4", 
    use_auth_token=True
).to("cuda")

prompt = "a photo of an astronaut riding a horse on mars"
with autocast("cuda"):
    image = pipe(prompt)["sample"][0]  
    
image.save("astronaut_rides_horse.png")
```

This method requires less setup but doesn't provide access to all the customization options available in the full repository.

Sources: [README.md:147-165]()

## 8. License and Usage Considerations

The Stable Diffusion model is released under the CreativeML Open RAIL-M license, which includes specific usage restrictions. Before using the model, especially for commercial applications, you should review these restrictions.

The model may reflect biases present in its training data. See [License and Usage Restrictions](#7) for full details on legal requirements and ethical considerations.

Sources: [README.md:50-52](), [LICENSE:1-83]()

---

# Page: Usage Guide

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

# Page: Text-to-Image Generation

# Text-to-Image Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/txt2img.py](scripts/txt2img.py)

</details>



## Purpose and Scope

This document explains how to use the text-to-image generation capabilities of the Stable Diffusion model. It covers the process of converting textual prompts into images using the `txt2img.py` script, explains command-line options, and details the underlying technical pipeline. For information about modifying existing images with text prompts, see [Image-to-Image Modification](#3.2).

Sources: [README.md:75-78](), [README.md:85-101]()

## Overview

Stable Diffusion's text-to-image generation transforms textual descriptions into high-quality images by using a latent diffusion model conditioned on text embeddings from a CLIP ViT-L/14 text encoder. The model operates in a compressed latent space, making it computationally efficient compared to pixel-space diffusion models.

### High-Level Text-to-Image Pipeline

```mermaid
flowchart LR
    TextPrompt["Text Prompt"] --> TextEncoder["CLIP ViT-L/14 Text Encoder"]
    TextEncoder --> TextEmbeddings["Text Embeddings"]
    TextEmbeddings --> UNET["UNet Backbone"]
    Noise["Random Noise"] --> UNET
    UNET --> DenoisedLatents["Denoised Latents"]
    DenoisedLatents --> Decoder["Autoencoder Decoder"]
    Decoder --> RawImage["Raw Image"]
    RawImage --> SafetyChecker["Safety Checker"]
    SafetyChecker --> Watermarker["Watermarker"]
    Watermarker --> FinalImage["Final Image"]
```

Sources: [README.md:14-20](), [README.md:79-80]()

## Basic Usage

The primary interface for text-to-image generation is the `txt2img.py` script located in the `scripts` directory. At its most basic, you can generate images by providing a text prompt:

```bash
python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse"
```

By default, this will:
- Use 50 DDIM sampling steps
- Generate 3 images at 512×512 resolution
- Use a guidance scale of 7.5
- Save both individual images and a grid in the `outputs/txt2img-samples` directory

Sources: [README.md:100-104](), [scripts/txt2img.py:98-235]()

## Command-Line Arguments

The `txt2img.py` script accepts numerous parameters to customize the generation process:

| Argument | Description | Default |
|----------|-------------|---------|
| `--prompt` | Text description for image generation | "a painting of a virus monster playing guitar" |
| `--outdir` | Output directory for generated images | "outputs/txt2img-samples" |
| `--ddim_steps` | Number of denoising steps | 50 |
| `--plms` | Use PLMS sampler instead of DDIM | False |
| `--dpm_solver` | Use DPM-Solver sampler | False |
| `--H` | Image height in pixels | 512 |
| `--W` | Image width in pixels | 512 |
| `--scale` | Unconditional guidance scale | 7.5 |
| `--seed` | Random seed for reproducibility | 42 |
| `--n_samples` | Number of images per prompt (batch size) | 3 |
| `--n_iter` | Number of batch iterations | 2 |
| `--from-file` | Load prompts from a text file | None |
| `--fixed_code` | Use same starting noise for all samples | False |
| `--skip_grid` | Skip saving the grid of all images | False |
| `--skip_save` | Skip saving individual images | False |

Sources: [scripts/txt2img.py:98-235](), [README.md:107-140]()

## Implementation Details

### Code-Level Pipeline

The following diagram illustrates the core code execution flow in `txt2img.py`:

```mermaid
flowchart TD
    main["main()"] --> parser["ArgumentParser"]
    parser --> loadModel["load_model_from_config()"]
    loadModel --> selectSampler["Initialize Sampler (DDIMSampler/PLMSSampler/DPMSolverSampler)"]
    selectSampler --> watermark["WatermarkEncoder"]
    watermark --> processPrompts["Process prompt input"]
    processPrompts --> samplingLoop["Sampling Loop"]
    
    subgraph "Generation Pipeline"
        samplingLoop --> getCondEmpty["model.get_learned_conditioning(empty)"]
        getCondEmpty --> unconditional["Unconditional guidance 'uc'"]
        samplingLoop --> getCondText["model.get_learned_conditioning(prompt)"]
        getCondText --> conditioning["Text conditioning 'c'"]
        
        unconditional --> samplerSample["sampler.sample()"]
        conditioning --> samplerSample
        samplerSample --> latents["samples_ddim (latents)"]
        
        latents --> decodeFirstStage["model.decode_first_stage()"]
        decodeFirstStage --> rawImages["x_samples_ddim (pixel images)"]
        
        rawImages --> checkSafety["check_safety()"]
        checkSafety --> safeImages["x_checked_image"]
        
        safeImages --> putWatermark["put_watermark()"]
        putWatermark --> saveImage["Save individual images"]
    end
    
    saveImage --> createGrid["Create and save image grid"]
```

Sources: [scripts/txt2img.py:98-348]()

### Sampler Selection and Relationship

The script supports three different samplers, each with different characteristics:

```mermaid
classDiagram
    class Sampler {
        +sample()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    class DPMSolverSampler {
        +sample()
    }
    
    Sampler <|-- DDIMSampler
    Sampler <|-- PLMSSampler
    Sampler <|-- DPMSolverSampler
```

- **DDIMSampler**: Default sampler, implements Denoising Diffusion Implicit Models approach
- **PLMSSampler**: Alternative sampler that can achieve good results with fewer steps
- **DPMSolverSampler**: More recent sampler with improved efficiency

Sources: [scripts/txt2img.py:251-256](), [README.md:103]()

## Key Technical Components

### Unconditional Guidance

Text-to-image diffusion models use classifier-free guidance to improve adherence to the text prompt. The implementation calculates:

```
ε_θ(x_t, c) = ε_θ(x_t, ∅) + scale * (ε_θ(x_t, c) - ε_θ(x_t, ∅))
```

Where:
- `ε_θ(x_t, c)` is the noise prediction with the text conditioning
- `ε_θ(x_t, ∅)` is the noise prediction without conditioning (empty prompt)
- `scale` is the guidance scale (default: 7.5)

This is implemented in the code by generating both a conditioned and unconditioned prediction, then interpolating between them based on the scale parameter.

Sources: [scripts/txt2img.py:296-301](), [scripts/txt2img.py:200-204]()

### Safety Checking

The `check_safety()` function uses the Stable Diffusion safety checker model to detect potentially unsafe content. For detected unsafe images, it replaces them with a safe alternative image.

```python
def check_safety(x_image):
    safety_checker_input = safety_feature_extractor(numpy_to_pil(x_image), return_tensors="pt")
    x_checked_image, has_nsfw_concept = safety_checker(images=x_image, clip_input=safety_checker_input.pixel_values)
    for i in range(len(has_nsfw_concept)):
        if has_nsfw_concept[i]:
            x_checked_image[i] = load_replacement(x_checked_image[i])
    return x_checked_image, has_nsfw_concept
```

Sources: [scripts/txt2img.py:88-95](), [scripts/txt2img.py:317]()

### Watermarking

An invisible watermark is added to all generated images to help identify them as AI-generated content. This is implemented using the `WatermarkEncoder` class from the `imwatermark` library.

```python
def put_watermark(img, wm_encoder=None):
    if wm_encoder is not None:
        img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
        img = wm_encoder.encode(img, 'dwtDct')
        img = Image.fromarray(img[:, :, ::-1])
    return img
```

Sources: [scripts/txt2img.py:69-74](), [scripts/txt2img.py:261-264]()

## Advanced Usage Examples

### Generating Multiple Images from Different Prompts

To generate images from multiple prompts stored in a text file:

```bash
python scripts/txt2img.py --from-file prompts.txt --n_samples 1
```

Where `prompts.txt` contains one prompt per line.

### Controlling Randomness

To ensure reproducible results, set a specific seed:

```bash
python scripts/txt2img.py --prompt "cyberpunk city at night" --seed 42
```

To generate variations of the same composition, use the `--fixed_code` flag:

```bash
python scripts/txt2img.py --prompt "cyberpunk city at night" --n_samples 4 --fixed_code
```

### Adjusting Image Quality and Generation Time

For higher quality (but slower) generation:

```bash
python scripts/txt2img.py --prompt "fantasy landscape with mountains" --ddim_steps 100 --scale 9.0
```

For faster (but potentially lower quality) generation:

```bash
python scripts/txt2img.py --prompt "fantasy landscape with mountains" --ddim_steps 30 --scale 5.0
```

Sources: [README.md:85-101](), [scripts/txt2img.py:293-343]()

## Summary

The text-to-image generation capability of Stable Diffusion is implemented in the `txt2img.py` script, providing a flexible and powerful way to generate images from textual descriptions. The process involves text encoding, guided latent diffusion, decoding, safety checking, and watermarking. By adjusting various parameters, users can control the quality, style, and content of the generated images.

Sources: [README.md:14-20](), [README.md:79-104]()

---

# Page: Image-to-Image Modification

# Image-to-Image Modification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/txt2img.py](scripts/txt2img.py)

</details>



## Purpose and Scope

This document explains how to use Stable Diffusion for modifying existing images using text prompts. Unlike [Text-to-Image Generation](#3.1), which creates images from scratch, Image-to-Image modification (img2img) starts with an existing image and transforms it according to text-guided instructions. This feature enables various applications such as converting sketches into detailed artwork, changing artistic styles, and image upscaling.

Sources: [README.md:169-173](https://github.com/CompVis/stable-diffusion/blob/main/README.md:169-173)

## How Image-to-Image Modification Works

Image-to-Image modification in Stable Diffusion is based on the diffusion-denoising mechanism proposed by SDEdit. The process involves adding noise to an existing image (controlled by the "strength" parameter) and then denoising it under the guidance of a text prompt.

### Diffusion Mechanism

```mermaid
flowchart LR
    subgraph "Input Processing"
        InputImage["Input Image"] --> Encoder["Autoencoder Encoder"]
        Encoder --> LatentRepresentation["Latent Representation"]
        LatentRepresentation --> NoiseAdder["Add Noise (based on strength)"]
        Prompt["Text Prompt"] --> TextEncoder["CLIP Text Encoder"]
    end

    subgraph "Diffusion Process"
        NoiseAdder --> DenoisingUNet["Denoising UNet"]
        TextEncoder --> DenoisingUNet
        DenoisingUNet --> DenoisedLatent["Denoised Latent"]
    end

    subgraph "Output Generation"
        DenoisedLatent --> Decoder["Autoencoder Decoder"]
        Decoder --> OutputImage["Output Image"]
        OutputImage --> SafetyChecker["Safety Checker"]
        SafetyChecker --> Watermarker["Watermarker"]
        Watermarker --> FinalOutput["Final Output"]
    end
```

Sources: [README.md:169-173](https://github.com/CompVis/stable-diffusion/blob/main/README.md:169-173)

### Strength Parameter

The "strength" parameter controls the extent of image modification:

- Value ranges from 0.0 to 1.0
- Lower values (closer to 0.0) preserve more of the original image's content and structure
- Higher values (closer to 1.0) allow more variation but may produce results less semantically consistent with the input
- A value of 1.0 essentially ignores the input image's content (though it may retain some structural aspects)

Sources: [README.md:177-179](https://github.com/CompVis/stable-diffusion/blob/main/README.md:177-179)

## Technical Implementation

The img2img.py script shares much of its code architecture with txt2img.py, with key differences in how the initial latent representation is generated.

```mermaid
classDiagram
    class img2img_script {
        +load_model_from_config()
        +put_watermark()
        +check_safety()
        +main()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    class DPMSolverSampler {
        +sample()
    }
    
    class LatentDiffusion {
        +get_learned_conditioning()
        +decode_first_stage()
        +encode_first_stage()
    }
    
    img2img_script --> LatentDiffusion : "uses"
    img2img_script --> DDIMSampler : "uses"
    img2img_script --> PLMSSampler : "uses"
    img2img_script --> DPMSolverSampler : "uses"
```

Sources: [txt2img.py:1-352](https://github.com/CompVis/stable-diffusion/blob/main/scripts/txt2img.py:1-352)

### Key Differences from Text-to-Image

1. **Initial Latent Representation**:
   - txt2img: Starts with random noise
   - img2img: Encodes the input image to latent space, then adds noise based on strength parameter

2. **Sampling Process**:
   - txt2img: Runs for the full sampling steps
   - img2img: Skips the initial steps based on the strength parameter value

3. **Arguments**:
   - img2img requires additional parameters like `--init-img` and `--strength`

Sources: [README.md:169-190](https://github.com/CompVis/stable-diffusion/blob/main/README.md:169-190), [txt2img.py:98-248](https://github.com/CompVis/stable-diffusion/blob/main/scripts/txt2img.py:98-248)

## Using img2img.py

### Basic Usage

```bash
python scripts/img2img.py --prompt "A fantasy landscape, trending on artstation" --init-img <path-to-img.jpg> --strength 0.8
```

### Command-Line Parameters

Based on the txt2img.py implementation and the README information, img2img.py likely accepts the following key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--prompt` | The text description guiding the image modification | Required |
| `--init-img` | Path to the input image to be modified | Required |
| `--strength` | Control the degree of transformation (0.0-1.0) | Required |
| `--outdir` | Directory to save results | "outputs/img2img-samples" |
| `--ddim_steps` | Number of denoising steps | 50 |
| `--scale` | Unconditional guidance scale | 7.5 |
| `--n_samples` | Number of samples to generate per prompt | 1 |
| `--seed` | Random seed for reproducibility | Random |
| `--ddim_eta` | DDIM eta parameter | 0.0 |
| `--plms` | Use PLMS sampling instead of DDIM | False |
| `--dpm_solver` | Use DPM-Solver sampling | False |

Sources: [README.md:176-177](https://github.com/CompVis/stable-diffusion/blob/main/README.md:176-177), [txt2img.py:98-234](https://github.com/CompVis/stable-diffusion/blob/main/scripts/txt2img.py:98-234)

## Detailed Process Flow

```mermaid
flowchart TD
    Start["Start img2img.py"] --> LoadModel["Load Model from Config"]
    LoadModel --> ChooseSampler["Choose Sampler\n(DDIM, PLMS, or DPM-Solver)"]
    ChooseSampler --> LoadImage["Load Input Image"]
    LoadImage --> EncodeLat["Encode Image to Latent\nvia encode_first_stage()"]
    EncodeLat --> AddNoise["Add Noise based on\nstrength parameter"]
    AddNoise --> GetCond["Get Text Conditioning\nvia get_learned_conditioning()"]
    GetCond --> StartSampling["Start Sampling Process\n(skip initial steps based on strength)"]
    StartSampling --> Denoise["Run Denoising Loop"]
    Denoise --> DecodeLatent["Decode Latent to Image\nvia decode_first_stage()"]
    DecodeLatent --> SafetyCheck["Run Safety Checker"]
    SafetyCheck --> AddWatermark["Add Invisible Watermark"]
    AddWatermark --> SaveOutput["Save Output Image"]
    SaveOutput --> End["End"]
```

Sources: [txt2img.py:245-348](https://github.com/CompVis/stable-diffusion/blob/main/scripts/txt2img.py:245-348), [README.md:169-190](https://github.com/CompVis/stable-diffusion/blob/main/README.md:169-190)

## Practical Examples

### Converting Sketches to Artwork

One of the primary use cases for img2img is converting simple sketches or drawings into detailed artwork. The README demonstrates this with an example of a mountain sketch transformed into a detailed landscape.

#### Input Sketch
A rough sketch made in a paint program like Pinta.

#### Command
```bash
python scripts/img2img.py --prompt "A fantasy landscape, trending on artstation" --init-img sketch-mountains-input.jpg --strength 0.8
```

#### Output
The script produces multiple versions of the output image, each maintaining the basic structure of the mountains from the sketch but with added detail, texture, and artistic styling according to the prompt.

Sources: [README.md:174-189](https://github.com/CompVis/stable-diffusion/blob/main/README.md:174-189)

### Upscaling Generated Images

Another application of img2img is to upscale or enhance images previously generated by the model:

1. First, generate an image using txt2img.py
2. Use that image as input to img2img.py with a similar prompt but lower strength value
3. This process can enhance details while maintaining the overall composition

Sources: [README.md:190-191](https://github.com/CompVis/stable-diffusion/blob/main/README.md:190-191)

## Best Practices

1. **Strength Parameter Tuning**:
   - Start with medium values (0.5-0.7) and adjust based on results
   - Lower values (0.3-0.5) work well for style transfers while preserving content
   - Higher values (0.7-0.9) work better for significant content changes

2. **Prompt Engineering**:
   - Include style descriptions for consistent results
   - Be specific about elements you want to preserve or change
   - Use qualifiers like "detailed," "high quality," or specific artist styles

3. **Input Image Preparation**:
   - For sketches, use clear lines with good contrast
   - For photographs, consider pre-processing to enhance features you want to preserve
   - Input images with dimensions close to the model's training size (512x512) work best

Sources: [README.md:177-190](https://github.com/CompVis/stable-diffusion/blob/main/README.md:177-190)

## Conclusion

The Image-to-Image Modification feature in Stable Diffusion provides a powerful tool for guided image editing. By balancing the strength parameter and crafting appropriate prompts, users can achieve various effects from subtle style transfers to dramatic content transformations. The process builds on the same latent diffusion architecture as text-to-image generation but adapts it to work with existing visual content.

---

# Page: Command-Line Arguments and Options

# Command-Line Arguments and Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/txt2img.py](scripts/txt2img.py)

</details>



This document provides a comprehensive reference for all command-line arguments and options available in the Stable Diffusion repository. It covers the arguments for both the text-to-image (`txt2img.py`) and image-to-image (`img2img.py`) scripts, explaining their purpose, syntax, and effects on the generation process.

For information on how to use these scripts for image generation, see [Text-to-Image Generation](#3.1) and [Image-to-Image Modification](#3.2).

## 1. Command-Line Interface Overview

Stable Diffusion provides two main command-line interfaces:

- `txt2img.py` - Generates images from text prompts
- `img2img.py` - Modifies existing images based on text prompts

Both scripts share many common parameters while having some unique options specific to their functionality.

```mermaid
flowchart TD
    subgraph "User Interface"
        CMD["Command Line"]
        CMD --> |"txt2img.py"| T2I["Text-to-Image\nGeneration"]
        CMD --> |"img2img.py"| I2I["Image-to-Image\nModification"]
    end
    
    subgraph "Argument Categories"
        T2I --> InputOutput["Input/Output\nOptions"]
        T2I --> ModelConfig["Model\nConfiguration"]
        T2I --> SamplingParams["Sampling\nParameters"]
        T2I --> ImageParams["Image\nParameters"]
        T2I --> BatchParams["Batch\nProcessing"]
        
        I2I --> InputOutput
        I2I --> ModelConfig
        I2I --> SamplingParams
        I2I --> ImageParams
        I2I --> BatchParams
        I2I --> I2ISpec["I2I-Specific\nParameters"]
    end
```

Sources: [README.md:107-139](), [scripts/txt2img.py:99-235]()

## 2. Command-Line Arguments and Pipeline Flow

The following diagram illustrates how command-line arguments affect different components of the Stable Diffusion pipeline:

```mermaid
flowchart LR
    subgraph "Command-Line Arguments"
        Prompt["--prompt"]
        ModelArgs["--config\n--ckpt\n--laion400m"]
        SamplerArgs["--plms\n--dpm_solver\n--ddim_steps\n--ddim_eta\n--scale"]
        SeedArgs["--seed\n--fixed_code"]
        ImageArgs["--H\n--W\n--C\n--f"]
        BatchArgs["--n_iter\n--n_samples"]
        OutputArgs["--outdir\n--skip_grid\n--skip_save"]
        I2IArgs["--init-img\n--strength"]
    end
    
    subgraph "Pipeline Components"
        Model["load_model_from_config()"]
        Sampler["DDIMSampler\nPLMSSampler\nDPMSolverSampler"]
        Conditioning["get_learned_conditioning()"]
        SamplingProcess["sampler.sample()"]
        Decoding["decode_first_stage()"]
        SafetyChecker["check_safety()"]
        Watermarker["put_watermark()"]
        ImageSaving["Save Images"]
    end
    
    ModelArgs --> Model
    SamplerArgs --> Sampler
    SamplerArgs --> SamplingProcess
    Prompt --> Conditioning
    SeedArgs --> SamplingProcess
    ImageArgs --> SamplingProcess
    BatchArgs --> |"Loop Control"| SamplingProcess
    I2IArgs --> |"Only in img2img.py"| SamplingProcess
    
    Model --> Conditioning
    Model --> SamplingProcess
    Model --> Decoding
    Conditioning --> SamplingProcess
    SamplingProcess --> Decoding
    Decoding --> SafetyChecker
    SafetyChecker --> Watermarker
    Watermarker --> ImageSaving
    OutputArgs --> ImageSaving
```

Sources: [scripts/txt2img.py:251-257](), [scripts/txt2img.py:286-311]()

## 3. Common Arguments Reference

### 3.1 Input/Output Options

| Argument | Default | Description |
|----------|---------|-------------|
| `--prompt` | "a painting of a virus monster playing guitar" | The text prompt to use for generation |
| `--outdir` | "outputs/txt2img-samples" | Directory to save results to |
| `--from-file` | None | Path to a file containing prompts (one per line) |
| `--skip_grid` | False | Don't save a grid of all generated images |
| `--skip_save` | False | Don't save individual images (useful for benchmarking) |

Sources: [scripts/txt2img.py:101-124]()

### 3.2 Model Configuration

| Argument | Default | Description |
|----------|---------|-------------|
| `--config` | "configs/stable-diffusion/v1-inference.yaml" | Path to model configuration file |
| `--ckpt` | "models/ldm/stable-diffusion-v1/model.ckpt" | Path to model checkpoint |
| `--laion400m` | False | Use the LAION-400M model instead of Stable Diffusion |
| `--precision` | "autocast" | Evaluation precision (full or autocast) |

Sources: [scripts/txt2img.py:210-234]()

### 3.3 Sampling Parameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--ddim_steps` | 50 | Number of denoising steps |
| `--plms` | False | Use PLMS sampling instead of DDIM |
| `--dpm_solver` | False | Use DPM-Solver sampling |
| `--ddim_eta` | 0.0 | DDIM eta parameter (0.0 = deterministic) |
| `--fixed_code` | False | Use the same starting noise across all samples |
| `--scale` | 7.5 | Classifier-free guidance scale |
| `--seed` | 42 | Random seed for reproducible results |

Sources: [scripts/txt2img.py:125-156](), [scripts/txt2img.py:200-227]()

### 3.4 Image Parameters

| Argument | Default | Description |
|----------|---------|-------------|
| `--H` | 512 | Image height in pixels |
| `--W` | 512 | Image width in pixels |
| `--C` | 4 | Latent channels |
| `--f` | 8 | Downsampling factor |

Sources: [scripts/txt2img.py:163-186]()

### 3.5 Batch Processing

| Argument | Default | Description |
|----------|---------|-------------|
| `--n_iter` | 2 | Number of sampling iterations |
| `--n_samples` | 3 | Number of samples per prompt (batch size) |
| `--n_rows` | 0 | Number of rows in the output grid (default: n_samples) |

Sources: [scripts/txt2img.py:157-198]()

## 4. Script-Specific Arguments

### 4.1 txt2img.py Arguments

All arguments in the common reference apply to the `txt2img.py` script.

### 4.2 img2img.py Arguments

The `img2img.py` script includes all common arguments plus the following:

| Argument | Default | Description |
|----------|---------|-------------|
| `--init-img` | Required | Path to the input image |
| `--strength` | 0.8 | Noise strength (0.0-1.0); higher values allow more variation but less resemblance to the original |

Sources: [README.md:176-179]()

## 5. Argument Relationships and Dependencies

Some arguments work together or affect each other's behavior:

```mermaid
flowchart TD
    subgraph "Sampler Selection"
        Sampler["Default: DDIM Sampler"]
        plms["--plms"]
        dpm["--dpm_solver"]
        
        plms --> |"If enabled"| PLMSSampler["PLMSSampler"]
        dpm --> |"If enabled"| DPMSolver["DPMSolverSampler"]
        
        Sampler --> |"If neither --plms nor\n--dpm_solver enabled"| DDIMSampler["DDIMSampler"]
    end
    
    subgraph "Classifier-Free Guidance"
        scale["--scale"]
        scale --> |"scale = 1.0"| NoGuidance["No guidance\n(pure diffusion)"]
        scale --> |"scale > 1.0"| Guidance["Apply guidance\n(standard: 7.5)"]
    end
    
    subgraph "Input Modes"
        InputMode["Input Source"]
        prompt["--prompt"]
        file["--from-file"]
        
        prompt --> |"Single prompt"| SinglePrompt["Process one prompt"]
        file --> |"Multiple prompts"| MultiPrompt["Process prompt list"]
    end
    
    subgraph "Seed Handling"
        SeedMode["Noise Initialization"]
        seed["--seed"]
        fixed["--fixed_code"]
        
        seed --> |"Sets base seed"| SeedValue["Initialize RNG"]
        fixed --> |"If enabled"| SharedNoise["Same noise for all samples"]
    end
```

Sources: [scripts/txt2img.py:251-257](), [scripts/txt2img.py:267-278](), [scripts/txt2img.py:284-286]()

## 6. Usage Examples

### 6.1 Basic Text-to-Image Generation

```bash
python scripts/txt2img.py --prompt "a photograph of an astronaut riding a horse" --plms
```

This command generates images of an astronaut riding a horse using the PLMS sampler with default settings.

### 6.2 Customized Image Generation

```bash
python scripts/txt2img.py --prompt "a cyberpunk city at night" --H 768 --W 512 --n_samples 4 --n_iter 2 --seed 123 --scale 9.0
```

This command:
- Generates images of a cyberpunk city at night
- Sets image dimensions to 768×512 pixels
- Creates 4 samples per iteration for 2 iterations (8 total images)
- Uses a specific seed (123) for reproducibility
- Increases the guidance scale to 9.0 for stronger adherence to the prompt

### 6.3 Image-to-Image Modification

```bash
python scripts/img2img.py --prompt "A fantasy landscape, trending on artstation" --init-img input.jpg --strength 0.8
```

This command takes an input image and transforms it into a fantasy landscape, preserving 20% of the original structure.

## 7. Advanced Options

### 7.1 Sampler Selection

Stable Diffusion provides three sampling methods with different characteristics:

| Sampler | Flag | Description |
|---------|------|-------------|
| DDIM | Default | Denoising Diffusion Implicit Models - the baseline sampler |
| PLMS | `--plms` | Pseudo Linear Multistep - often provides better quality with fewer steps |
| DPM-Solver | `--dpm_solver` | Differential Probability Models Solver - typically faster for the same quality |

Sources: [scripts/txt2img.py:251-257](), [ldm/models/diffusion/ddim.py](), [ldm/models/diffusion/plms.py](), [ldm/models/diffusion/dpm_solver.py]()

### 7.2 Controlling Randomness

The generation process can be controlled with:

- `--seed` - Sets the random seed for reproducible results
- `--fixed_code` - Uses the same initial noise across all samples, causing variations to come only from the conditioning

Sources: [scripts/txt2img.py:284-286]()

### 7.3 Batch Processing from File

To process multiple prompts automatically:

1. Create a text file with one prompt per line
2. Use the `--from-file` option to specify this file
3. Set `--n_samples` to control how many images to generate per prompt

Sources: [scripts/txt2img.py:273-277]()

## 8. Performance Considerations

Various parameters can affect performance:

| Parameter | Performance Impact |
|-----------|-------------------|
| `--ddim_steps` | Higher values = more steps = better quality but slower generation |
| `--H` / `--W` | Larger dimensions require more memory and processing time |
| `--n_samples` | Higher batch sizes use more GPU memory but can be more efficient |
| `--precision` | "full" uses more memory but can be more accurate; "autocast" is faster |

Sources: [scripts/txt2img.py:125-130](), [scripts/txt2img.py:163-174](), [scripts/txt2img.py:229-234]()

## 9. Summary

The command-line interface for Stable Diffusion provides extensive control over the generation process through various arguments. This document has covered:

- Input and output options
- Model configuration parameters
- Sampling and generation controls
- Image dimension settings
- Batch processing options
- Script-specific arguments
- Example usage scenarios

Understanding these options allows users to fine-tune the generation process to achieve their desired results, balancing quality, speed, and variation according to their needs.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [assets/modelfigure.png](assets/modelfigure.png)
- [assets/results.gif](assets/results.gif)
- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)

</details>



This page provides a comprehensive technical overview of the Stable Diffusion v1 model architecture. Stable Diffusion is a latent diffusion model that combines an autoencoder with a diffusion model trained in the latent space of the autoencoder, making it more computationally efficient than pixel-space diffusion models while maintaining high-quality image generation.

For information about using the model, see [Usage Guide](#3). For detailed explanations of specific sampling methods, see [Sampling Methods](#4.2).

## High-Level Architecture Overview

Stable Diffusion operates by moving the diffusion process to a compressed latent space rather than working directly with pixels. This approach significantly reduces computational requirements without sacrificing generation quality.

```mermaid
graph TD
    subgraph "Input Processing"
        TextPrompt[/"Text Prompt"/] -->|"CLIP ViT-L/14"| TextEncoder["CondStageModel"]
        TextEncoder --> TextEmb["Text Embeddings"]
    end
    
    subgraph "Latent Diffusion Process"
        Noise[/"Random Noise"/] --> DiffusionUNet["UNet (DiffusionWrapper)"]
        TextEmb -->|"Cross-Attention"| DiffusionUNet
        Timestep[/"Timestep t"/] --> DiffusionUNet
        DiffusionUNet -->|"Denoised Latent"| LatentRep["Latent Representation"]
    end
    
    subgraph "Image Decoding"
        LatentRep --> Decoder["FirstStageModel.decode()"]
        Decoder --> Image[/"Generated Image"/]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:424-470]()

## Class Architecture

The system follows a class hierarchy that extends PyTorch Lightning's module system:

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +q_sample()
        +p_losses()
        +p_mean_variance()
        +p_sample()
        +p_sample_loop()
        -model: DiffusionWrapper
    }
    
    class LatentDiffusion {
        +first_stage_model: FirstStageModel
        +cond_stage_model: CondStageModel
        +scale_factor: float
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +apply_model()
    }
    
    class DiffusionWrapper {
        +conditioning_key: str
        +forward()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    DDPM --> DiffusionWrapper
    LatentDiffusion ..> DDIMSampler: uses for sampling
```

Sources: [ldm/models/diffusion/ddpm.py:44-123](), [ldm/models/diffusion/ddpm.py:424-470]()

## Core Components

### 1. DDPM Base Class

The `DDPM` class implements the core Denoising Diffusion Probabilistic Model functionality:

- `register_schedule()`: Sets up the noise schedule parameters (betas, alphas, etc.)
- `q_sample()`: Implements the forward process (adding noise)
- `p_sample()`: Implements a single denoising step of the reverse process
- `p_sample_loop()`: Executes the full reverse diffusion process
- `p_losses()`: Calculates training losses

```mermaid
graph TD
    subgraph "DDPM Diffusion Process"
        direction LR
        Start["Start"] --> Register["register_schedule()"]
        Register --> AddNoise["q_sample(x_start, t, noise)"]
        AddNoise --> ModelPred["model(x_noisy, t)"]
        ModelPred --> Loss["p_losses()"]
        
        GenStart["Start (Generation)"] --> RandNoise["Random Noise"]
        RandNoise --> LoopSample["p_sample_loop()"]
        LoopSample --> SingleStep["p_sample(x, t)"]
        SingleStep --> MeanVar["p_mean_variance(x, t)"]
        MeanVar --> Out["Output Image"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:44-123](), [ldm/models/diffusion/ddpm.py:204-250](), [ldm/models/diffusion/ddpm.py:252-272]()

### 2. Latent Diffusion Model

The `LatentDiffusion` class extends `DDPM` to operate in the latent space:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `first_stage_model` | Autoencoder (encoder/decoder) | Typically an `AutoencoderKL` instance |
| `cond_stage_model` | Text encoder | Typically a CLIP ViT-L/14 model |
| `scale_factor` | Scales latent representations | Used to normalize variance |
| `model` (inherited) | UNet backbone | Main diffusion model |

Key methods:

- `encode_first_stage()`: Converts images to latent representations
- `decode_first_stage()`: Converts latent representations to images
- `get_learned_conditioning()`: Gets conditioning embeddings from text
- `apply_model()`: Applies the UNet model to perform denoising

Sources: [ldm/models/diffusion/ddpm.py:424-564](), [ldm/models/diffusion/ddpm.py:706-824](), [ldm/models/diffusion/ddpm.py:825-992]()

### 3. UNet Architecture

The UNet is wrapped in a `DiffusionWrapper` class and is the backbone of the diffusion model:

```mermaid
graph TD
    subgraph "UNet Architecture"
        Input["Noisy Latent z_t"] --> InputBlocks["Input Blocks"]
        TimeEmb["Timestep Embedding t"] --> InputBlocks
        
        InputBlocks --> MiddleBlock["Middle Block"]
        
        TextEmb["Text Embeddings c"] --> CrossAttention["Cross-Attention Layers"]
        CrossAttention --> MiddleBlock
        CrossAttention --> InputBlocks
        CrossAttention --> OutputBlocks
        
        MiddleBlock --> OutputBlocks["Output Blocks"]
        TimeEmb --> OutputBlocks
        
        OutputBlocks --> Output["Predicted Noise ε or Clean Latent z_0"]
    end
```

The UNet processes the noisy latent representation and predicts either the noise that was added (in `eps` parameterization) or the clean latent (in `x0` parameterization). Cross-attention layers enable text conditioning by allowing text embeddings to influence the denoising process.

Sources: [ldm/models/diffusion/ddpm.py:86-87](), [ldm/models/diffusion/ddpm.py:231-241](), [ldm/models/diffusion/ddpm.py:891-992]()

### 4. Autoencoder

The autoencoder consists of an encoder and decoder:

- **Encoder**: Compresses images to a latent space with a downsampling factor of 8
- **Decoder**: Reconstructs images from latent representations

For a 512×512 image, the latent representation has a spatial dimension of 64×64.

```mermaid
graph LR
    subgraph "Autoencoder"
        Image["Image (H×W×3)"] --> Encoder["first_stage_model.encode()"]
        Encoder --> Latent["Latent (H/8×W/8×4)"]
        Latent --> Decoder["first_stage_model.decode()"]
        Decoder --> ReconImage["Reconstructed Image (H×W×3)"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:502-508](), [ldm/models/diffusion/ddpm.py:706-763](), [ldm/models/diffusion/ddpm.py:825-863]()

### 5. Text Encoder

The text encoder is a pre-trained CLIP ViT-L/14 model:

```mermaid
graph LR
    subgraph "Text Encoding"
        Text["Text Prompt"] --> CLIPEncoder["cond_stage_model (CLIP ViT-L/14)"]
        CLIPEncoder --> Embeddings["Text Embeddings"]
        Embeddings --> CrossAttention["Used in UNet Cross-Attention"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:509-529](), [ldm/models/diffusion/ddpm.py:551-562]()

## Conditioning Mechanisms

Stable Diffusion supports different conditioning mechanisms controlled by the `conditioning_key` parameter:

| Conditioning Key | Mechanism | Internal Key |
|------------------|-----------|--------------|
| `'crossattn'` | Cross-attention conditioning | `'c_crossattn'` |
| `'concat'` | Concatenation conditioning | `'c_concat'` |
| `None` | Unconditional generation | N/A |

The most common mechanism is cross-attention, where text embeddings influence the UNet through cross-attention layers.

Sources: [ldm/models/diffusion/ddpm.py:29-31](), [ldm/models/diffusion/ddpm.py:442-448](), [ldm/models/diffusion/ddpm.py:891-901]()

## Diffusion Process

### Forward Process (Training)

During training, the forward diffusion process adds noise to the latent representations according to a predefined schedule:

```mermaid
graph LR
    Image["Input Image"] -->|"encode_first_stage()"| LatentZ["Clean Latent z₀"]
    LatentZ -->|"q_sample(x_start, t, noise)"| NoisyLatent["Noisy Latent z_t"]
    NoisyLatent -->|"apply_model()"| UNet["UNet"]
    Timestep["Timestep t"] --> UNet
    TextEmb["Text Embeddings c"] -->|"cross-attention"| UNet
    UNet --> PredictedNoise["Predicted Noise ε"]
    
    PredictedNoise --> Loss["p_losses()"]
    TrueNoise["True Noise ε"] --> Loss
```

Sources: [ldm/models/diffusion/ddpm.py:274-278](), [ldm/models/diffusion/ddpm.py:1012-1016]()

### Reverse Process (Inference)

During inference, the reverse diffusion process gradually denoises random noise into a clean latent representation:

```mermaid
graph LR
    RandomNoise["Random Noise z_T"] -->|"p_sample_loop()"| UNet["UNet"]
    Timestep["Timestep t"] --> UNet
    TextEmb["Text Embeddings c"] -->|"cross-attention"| UNet
    UNet --> Denoised["Denoised Latent z_{t-1}"]
    Denoised --> RepeatProcess["Repeat Process"]
    RepeatProcess --> FinalLatent["Final Latent z₀"]
    FinalLatent -->|"decode_first_stage()"| Image["Generated Image"]
```

Sources: [ldm/models/diffusion/ddpm.py:252-265]()

## Parameterization

The model supports two parameterization modes:

1. **`eps` parameterization** (default): The UNet predicts the noise that was added
2. **`x0` parameterization**: The UNet directly predicts the clean latent

```python
# Simplified from p_losses method
if self.parameterization == "eps":
    target = noise  # UNet predicts the noise
elif self.parameterization == "x0":
    target = x_start  # UNet predicts the clean latent
```

Sources: [ldm/models/diffusion/ddpm.py:76-78](), [ldm/models/diffusion/ddpm.py:300-305]()

## Training Configuration

The model is trained with the following configuration:

- **Optimizer**: AdamW
- **Learning Rate**: Warmed up to 0.0001 for 10,000 steps, then constant
- **Batch Size**: 2048 (32 × 8 × 2 × 4)
- **Hardware**: 32 × 8 × A100 GPUs
- **Loss Function**: Default is L2 (MSE) loss

Sources: [Stable_Diffusion_v1_Model_Card.md:91-113]()

## Generation Pipeline

The complete image generation pipeline involves:

1. **Text Encoding**: The text prompt is encoded to produce text embeddings
2. **Random Noise Initialization**: Start with random noise in the latent space
3. **Iterative Denoising**: Apply the UNet to gradually denoise the latent
4. **Decoding**: The final denoised latent is decoded to produce the output image

Different sampling strategies can be used for the iterative denoising step, offering different trade-offs between speed and quality. See [Sampling Methods](#4.2) for details.

```mermaid
graph TD
    Start["Start"] --> EncodeText["Get text embeddings from prompt"]
    EncodeText --> InitNoise["Initialize random noise"]
    InitNoise --> DenoiseLoop["Iteratively denoise using UNet (p_sample_loop)"]
    DenoiseLoop --> Decode["Decode final latent to image"]
    Decode --> End["Generated Image"]
```

Sources: [ldm/models/diffusion/ddpm.py:252-272]()

## Technical Implementation Details

### Noise Schedule

The model uses a predefined noise schedule that determines how noise is added during the forward process:

```python
# Schedule types
beta_schedule = "linear"  # Options: "linear", "cosine", etc.
linear_start = 1e-4
linear_end = 2e-2
```

The `register_schedule` method calculates various coefficients used in the diffusion process, including alphas, betas, and posterior parameters.

Sources: [ldm/models/diffusion/ddpm.py:117-169]()

### EMA (Exponential Moving Average)

The model optionally maintains an exponential moving average (EMA) of model weights for more stable performance:

```python
if self.use_ema:
    self.model_ema = LitEma(self.model)
```

Sources: [ldm/models/diffusion/ddpm.py:88-91](), [ldm/models/diffusion/ddpm.py:171-184]()

### Scaling Factor

The model applies a scaling factor to latent representations to normalize their variance:

```python
# Scaling latent representations
z = self.scale_factor * encoder_posterior
```

This can be a fixed value or automatically determined from the data.

Sources: [ldm/models/diffusion/ddpm.py:456-459](), [ldm/models/diffusion/ddpm.py:477-491](), [ldm/models/diffusion/ddpm.py:543-549]()

## Limitations

The Stable Diffusion v1 model has several limitations:

- Limited photorealism compared to larger models
- Cannot render legible text
- Poor performance on compositional tasks (e.g., "A red cube on top of a blue sphere")
- Issues with face generation
- Primarily works with English prompts
- May exhibit memorization of training data

For a full list of limitations, see [License and Usage Restrictions](#7).

Sources: [Stable_Diffusion_v1_Model_Card.md:58-71]()

This wiki page provides an overview of the Stable Diffusion v1 model architecture. For more specific details about individual components, please refer to the linked wiki pages.

---

# Page: Latent Diffusion Model

# Latent Diffusion Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)
- [ldm/modules/diffusionmodules/openaimodel.py](ldm/modules/diffusionmodules/openaimodel.py)
- [ldm/modules/encoders/modules.py](ldm/modules/encoders/modules.py)
- [ldm/modules/x_transformer.py](ldm/modules/x_transformer.py)
- [ldm/util.py](ldm/util.py)

</details>



## Purpose and Scope

This document describes the Latent Diffusion Model (LDM) implementation in the Stable Diffusion codebase. The LDM is the core architecture that enables Stable Diffusion to generate high-quality images from text prompts or modify existing images. Unlike traditional diffusion models that operate in pixel space, LDM operates in a compressed latent space, significantly reducing computational requirements while maintaining generation quality.

For information about the different sampling strategies used with LDM, see [Sampling Methods](#4.2).
For details on the UNet architecture used, see [UNet Architecture](#4.3).
For information about text conditioning mechanisms, see [Text Conditioning](#4.4).

Sources: [ldm/models/diffusion/ddpm.py:424-469](). [Stable_Diffusion_v1_Model_Card.md:9-10]()

## Core Components and Architecture

The Latent Diffusion Model combines several key components that work together to generate images:

```mermaid
flowchart TD
    subgraph "Latent Diffusion Model"
        FirstStage["First Stage Model\n(Autoencoder)"]
        CondStage["Conditioning Stage Model\n(CLIP Text Encoder)"]
        DiffusionModel["Diffusion Model\n(UNet)"]
        
        FirstStage -->|"Latent Space\nEncoding/Decoding"| DiffusionModel
        CondStage -->|"Text Embeddings\n(Cross-Attention)"| DiffusionModel
    end
    
    Text["Text Prompt"] --> CondStage
    Image["Input/Output Image"] --> FirstStage
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class FirstStage,CondStage,DiffusionModel component;
```

The three primary components are:

1. **First Stage Model**: An autoencoder (typically AutoencoderKL) that compresses images into a lower-dimensional latent space and reconstructs them
2. **Conditioning Stage Model**: Typically a CLIP text encoder that converts text prompts into embeddings
3. **Diffusion Model**: A UNet-based network that performs the denoising diffusion process in latent space

Sources: [ldm/models/diffusion/ddpm.py:424-469](). [Stable_Diffusion_v1_Model_Card.md:92-96]()

## Implementation Details

The LDM is implemented through the `LatentDiffusion` class in `ddpm.py`, which extends the base `DDPM` (Denoising Diffusion Probabilistic Model) class.

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +p_sample_loop()
        +q_sample()
        +p_losses()
        +model: DiffusionWrapper
    }
    
    class LatentDiffusion {
        +first_stage_model: AutoencoderKL
        +cond_stage_model: CLIPTextModel
        +scale_factor: float
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +sample()
        +conditioning_key: string
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
```

### Key Class Attributes

The `LatentDiffusion` class maintains several important attributes:

- `first_stage_model`: The autoencoder for latent space operations
- `cond_stage_model`: The text encoder (typically CLIP)
- `scale_factor`: Controls the scaling of the latent representations
- `conditioning_key`: Determines the conditioning mechanism (`"crossattn"` or `"concat"`)

Sources: [ldm/models/diffusion/ddpm.py:424-469](). [ldm/models/diffusion/ddpm.py:502-508](). [ldm/models/diffusion/ddpm.py:509-528]()

### Key Methods

#### 1. Latent Space Operations

```python
# Encoding to latent space
def encode_first_stage(self, x):
    # Convert image to latent representation
    # Returns latent encodings

# Decoding from latent space
def decode_first_stage(self, z):
    # Convert latent representation to image
    # Returns reconstructed image
```

These methods handle the conversion between pixel space and latent space, using the `first_stage_model`.

#### 2. Conditioning Operations

```python
# Process text prompts into conditioning vectors
def get_learned_conditioning(self, c):
    # Convert text prompt to conditioning vector
    # Returns conditioning embeddings
```

This method processes text prompts using the `cond_stage_model` (CLIP text encoder).

#### 3. Sampling and Generation

```python
# Generate samples using the diffusion process
def sample(self, ...):
    # Run denoising diffusion process in latent space
    # Returns generated samples
```

The sampling process leverages the base `p_sample_loop` method from the `DDPM` class, operating in latent space.

Sources: [ldm/models/diffusion/ddpm.py:825-863](). [ldm/models/diffusion/ddpm.py:706-762](). [ldm/models/diffusion/ddpm.py:551-562]()

## Generation Pipeline

The image generation pipeline follows these steps:

```mermaid
flowchart LR
    subgraph "Input Processing"
        TextPrompt["Text Prompt"] -->|"get_learned_conditioning()"| TextEmb["Text Embeddings"]
        Noise["Random Noise"] -->|"Starting Point"| LatentNoise["Noisy Latent"]
    end
    
    subgraph "Denoising Process"
        LatentNoise -->|"p_sample_loop()"| DenoisedLatent["Denoised Latent"]
        TextEmb -->|"Cross-Attention"| DenoisedLatent
    end
    
    subgraph "Output Generation"
        DenoisedLatent -->|"decode_first_stage()"| FinalImage["Generated Image"]
    end
```

1. **Text Processing**: The text prompt is encoded to embeddings via `get_learned_conditioning()`
2. **Initialization**: The process starts with random noise in latent space
3. **Denoising**: The model iteratively denoises the latent representation via `p_sample_loop()`, guided by text embeddings
4. **Decoding**: The final denoised latent is converted back to an image via `decode_first_stage()`

Sources: [ldm/models/diffusion/ddpm.py:252-272](). [ldm/models/diffusion/ddpm.py:706-762]()

## Diffusion Process

The diffusion process consists of two parts:

### Forward Process (Adding Noise)

```mermaid
graph LR
    z0["Clean Latent (z₀)"] --> q["q_sample()"] --> zt["Noisy Latent (z_t)"]
    noise["Gaussian Noise (ε)"] --> q
    t["Timestep (t)"] --> q
```

The forward diffusion process adds noise to clean latent representations according to a predefined schedule. This is used during training and implemented via the `q_sample()` method:

```python
def q_sample(self, x_start, t, noise=None):
    # Adds noise to x_start according to timestep t
    # Formula: sqrt(alpha_cumprod) * x_start + sqrt(1-alpha_cumprod) * noise
```

Sources: [ldm/models/diffusion/ddpm.py:274-277]()

### Reverse Process (Removing Noise)

```mermaid
graph RL
    zt["Noisy Latent (z_t)"] --> p["p_sample()"] --> ztm1["Less Noisy Latent (z_{t-1})"]
    model["UNet Model\n(Noise Predictor)"] --> p
    t["Timestep (t)"] --> p
    cond["Conditioning\n(Text Embeddings)"] --> model
```

The reverse diffusion process gradually removes noise starting from pure noise, guided by the conditioning. This is used during generation and implemented via the `p_sample()` and `p_sample_loop()` methods.

For each denoising step:
1. The UNet predicts the noise in the current latent
2. The model computes the next (less noisy) latent using this prediction
3. The process repeats until reaching a clean latent (t=0)

Sources: [ldm/models/diffusion/ddpm.py:243-250](). [ldm/models/diffusion/ddpm.py:252-272]()

## Text Conditioning

Text conditioning is a crucial aspect of the LDM, enabling text-to-image generation. The primary mechanism is cross-attention between text embeddings and the UNet's intermediate representations:

```mermaid
flowchart TD
    subgraph "Conditioning Process"
        TextPrompt["Text Prompt"] -->|"CLIP Tokenizer"| Tokens["Text Tokens"]
        Tokens -->|"CLIP Text Encoder"| TextEmb["Text Embeddings"]
        TextEmb -->|"get_learned_conditioning()"| CondVector["Conditioning Vector"]
        
        subgraph "UNet Denoising"
            LatentInput["Latent Input"] --> ResBlocks["Residual Blocks"]
            ResBlocks --> CrossAttn["Cross-Attention Layers"]
            CrossAttn --> Output["Denoised Output"]
            CondVector -->|"Context for\nCross-Attention"| CrossAttn
        end
    end
```

The cross-attention mechanism works as follows:
1. Text embeddings serve as "keys" and "values" in the attention mechanism
2. UNet features serve as "queries"
3. This allows the UNet to selectively focus on relevant parts of the text embeddings during denoising

The conditioning type is determined by the `conditioning_key` parameter, typically set to `"crossattn"` for text-to-image generation.

Sources: [ldm/modules/encoders/modules.py:137-162](). [ldm/modules/x_transformer.py:215-267]()

## Scale Factor and Latent Representation

The LDM uses a scale factor to normalize the latent space representations:

```python
# During encoding
z = self.scale_factor * encoder_posterior.sample()

# During decoding
z = 1. / self.scale_factor * z
```

This scaling improves training stability and ensures that the latent space has appropriate statistical properties. The scale factor is either predefined or automatically determined based on the standard deviation of encoded images.

Sources: [ldm/models/diffusion/ddpm.py:542-549](). [ldm/models/diffusion/ddpm.py:706-714]()

## Training vs. Inference

The `LatentDiffusion` class uses different methods during training and inference:

### Training

During training, the model:
1. Encodes real images to latent space using `encode_first_stage()`
2. Adds noise via `q_sample()`
3. Predicts either the noise or the clean latent depending on the `parameterization`
4. Computes loss using `p_losses()`

### Inference

During inference (sampling), the model:
1. Starts with random noise in latent space
2. Progressively denoises via `p_sample_loop()`
3. Decodes the final clean latent using `decode_first_stage()`

Sources: [ldm/models/diffusion/ddpm.py:293-321](). [ldm/models/diffusion/ddpm.py:252-272]()

## Conclusion

The Latent Diffusion Model is a sophisticated architecture that operates in a compressed latent space, enabling efficient high-quality image generation. Through the combination of an autoencoder, diffusion model, and text conditioning, it forms the core of Stable Diffusion's text-to-image capabilities. The implementation in this repository provides a complete framework for both training and using LDMs for various generative tasks.

Sources: [ldm/models/diffusion/ddpm.py:424-469](). [Stable_Diffusion_v1_Model_Card.md:9-10]()

---

# Page: Sampling Methods

# Sampling Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ldm/models/diffusion/ddim.py](ldm/models/diffusion/ddim.py)
- [ldm/models/diffusion/dpm_solver/__init__.py](ldm/models/diffusion/dpm_solver/__init__.py)
- [ldm/models/diffusion/dpm_solver/dpm_solver.py](ldm/models/diffusion/dpm_solver/dpm_solver.py)
- [ldm/models/diffusion/dpm_solver/sampler.py](ldm/models/diffusion/dpm_solver/sampler.py)
- [ldm/modules/diffusionmodules/util.py](ldm/modules/diffusionmodules/util.py)

</details>



## Introduction

This page documents the sampling methods implemented in the Stable Diffusion codebase. Sampling methods are algorithms that determine how the latent noise is progressively denoised to generate images. The choice of sampler impacts both image quality and generation speed, offering different trade-offs for different use cases.

For information on the overall diffusion model architecture, see [Latent Diffusion Model](#4.1).

Sources: [ldm/models/diffusion/ddim.py:1-3](), [ldm/models/diffusion/dpm_solver/sampler.py:1-3]()

## Overview of Sampling Methods

Stable Diffusion implements multiple sampling strategies, each with unique characteristics:

```mermaid
flowchart LR
    subgraph "Diffusion Process"
        Noise["Random Noise"] --> |"Step by Step<br>Denoising"| Clean["Clean Image"]
    end

    subgraph "Sampling Methods"
        DDIM["DDIMSampler"] -->|"Deterministic<br>Fast"| Diffusion
        PLMS["PLMSSampler"] -->|"Higher Quality"| Diffusion
        DPM["DPMSolverSampler"] -->|"Fastest<br>Convergence"| Diffusion
    end
```

The repository provides three main samplers:

1. **DDIM (Denoising Diffusion Implicit Models)**: A deterministic sampling method that allows for faster sampling with fewer steps.
2. **PLMS (Pseudo Linear Multistep)**: A higher-order solver that improves upon DDIM.
3. **DPM-Solver**: A fast solver with higher-order convergence, offering the best speed/quality trade-off.

Sources: [ldm/models/diffusion/ddim.py](), [ldm/models/diffusion/dpm_solver/sampler.py]()

## Sampler Structure and Integration

Each sampler follows a common interface pattern to integrate with the Latent Diffusion Model:

```mermaid
classDiagram
    class "AbstractSampler" {
        +model
        +register_buffer()
        +sample(S, batch_size, shape, etc)
    }
    
    class "DDIMSampler" {
        +ddim_sampling()
        +p_sample_ddim()
        +make_schedule()
    }
    
    class "DPMSolverSampler" {
        +sample()
    }
    
    AbstractSampler <|-- DDIMSampler
    AbstractSampler <|-- DPMSolverSampler
    
    class "DPM_Solver" {
        +noise_prediction_fn()
        +data_prediction_fn()
        +singlestep_dpm_solver_update()
        +multistep_dpm_solver_update()
    }
    
    DPMSolverSampler --> DPM_Solver: uses
    
    class "NoiseScheduleVP" {
        +marginal_lambda()
        +marginal_alpha()
        +marginal_std()
    }
    
    DPM_Solver --> NoiseScheduleVP: uses
```

All samplers follow a similar pattern:
- They take the diffusion model as input during initialization
- They register model parameters like `alphas_cumprod` as buffers
- They implement a `sample()` method with a consistent interface
- They handle both conditional and unconditional guidance

Sources: [ldm/models/diffusion/ddim.py:12-24](), [ldm/models/diffusion/dpm_solver/sampler.py:8-19]()

## DDIM Sampler

The DDIM (Denoising Diffusion Implicit Models) sampler is a deterministic sampling method that allows for significantly fewer sampling steps than the original DDPM (Denoising Diffusion Probabilistic Models) approach.

### Key Components

```mermaid
flowchart TB
    Init["Initialize DDIMSampler<br>with model"] --> Schedule["make_schedule()<br>Prepare timesteps and parameters"]
    Schedule --> Sample["sample()<br>Entry point for sampling"]
    Sample --> DDIMSampling["ddim_sampling()<br>Iterative denoising"]
    DDIMSampling --> PSample["p_sample_ddim()<br>Single denoising step"]
    
    subgraph "p_sample_ddim Details"
        Model["Model prediction<br>model.apply_model()"] --> Pred["Predict x0<br>from noise"]
        Pred --> Dir["Compute direction<br>to noisy sample"]
        Dir --> AddNoise["Optional noise addition<br>controlled by eta"]
        AddNoise --> NextSample["Compute x_t-1<br>from x_t"]
    end
```

### Implementation

The DDIMSampler is defined in [ldm/models/diffusion/ddim.py]() and offers:

1. **Scheduling**: The `make_schedule` method creates a sequence of timesteps for the sampling process, converting between the full diffusion timesteps and a reduced subset for faster sampling.

2. **Sampling Process**:
   - The `sample` method is the main entry point
   - It prepares parameters and calls `ddim_sampling` 
   - This performs iterative denoising, calling `p_sample_ddim` at each step

3. **Single Step Denoising**: 
   - `p_sample_ddim` performs a single denoising step
   - It supports classifier-free guidance via the `unconditional_guidance_scale` parameter
   - The parameter `eta` controls the stochasticity - at `eta=0.0` the process is deterministic

### Key Parameters

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `S` | Number of sampling steps | Fewer steps are faster but may reduce quality |
| `eta` | Controls stochasticity | 0.0 for deterministic, 1.0 for stochastic |
| `unconditional_guidance_scale` | Guidance strength | Higher values increase adherence to the prompt |

Sources: [ldm/models/diffusion/ddim.py:56-111](), [ldm/models/diffusion/ddim.py:166-204]()

## DPM-Solver

DPM-Solver is an advanced, fast sampler that offers higher-order convergence for diffusion models, allowing for high-quality results with very few steps.

### Architecture

```mermaid
flowchart TB
    DPMSampler["DPMSolverSampler"] --> ModelFn["model_wrapper()<br>Creates model function"]
    ModelFn --> Solver["DPM_Solver<br>The core solver"]
    Solver --> Sample["solver.sample()<br>Performs sampling"]
    
    subgraph "DPM-Solver Components"
        NoiseSchedule["NoiseScheduleVP<br>Manages noise schedule"] <--> Solver
        SingleStep["singlestep_dpm_solver_update()<br>1st/2nd/3rd order solvers"] <--> Solver
        MultiStep["multistep_dpm_solver_update()<br>Multi-step implementation"] <--> Solver
    end
```

### Implementation

The DPM-Solver is composed of multiple components:

1. **DPMSolverSampler** ([ldm/models/diffusion/dpm_solver/sampler.py:8-82]()): 
   - The class that interfaces with the Stable Diffusion model
   - Implements the `sample` method expected by the pipeline

2. **NoiseScheduleVP** ([ldm/models/diffusion/dpm_solver/dpm_solver.py:6-174]()):
   - Handles noise scheduling for the variance preserving (VP) SDE
   - Supports both discrete-time and continuous-time diffusion models
   - Provides methods for computing alpha, sigma, and lambda values

3. **DPM_Solver** ([ldm/models/diffusion/dpm_solver/dpm_solver.py:351-1300]()):
   - The core implementation of the DPM-Solver algorithm
   - Supports both single-step and multi-step solvers
   - Implements 1st, 2nd, and 3rd order methods

### Key Features

1. **Higher-Order Solvers**:
   - First-order: Equivalent to DDIM
   - Second-order: Better accuracy with a small computational overhead
   - Third-order: Highest accuracy, especially with few steps

2. **Solution Methods**:
   - Singlestep: Apply higher-order methods directly
   - Multistep: Use information from previous steps for better efficiency

3. **Solver Types**:
   - `dpm_solver`: Default solver type
   - `taylor`: Alternative implementation with slightly different characteristics

### Configuration Options

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `steps` (`S`) | Number of solver steps | 10-50 (fewer than DDIM) |
| `skip_type` | Method for spacing timesteps | 'time_uniform' (default for high-res) |
| `method` | Solution method | 'multistep' or 'singlestep' |
| `order` | Order of the solver | 1, 2, or 3 |

Sources: [ldm/models/diffusion/dpm_solver/sampler.py:21-82](), [ldm/models/diffusion/dpm_solver/dpm_solver.py:351-450]()

## Comparison and Usage Recommendations

### Performance Comparison

| Sampler | Speed | Quality | Recommended Steps | Use Case |
|---------|-------|---------|------------------|----------|
| DDIM | Moderate | Good | 50-100 | Good balance of speed and quality |
| PLMS | Moderate | Better | 50-70 | When quality matters more than speed |
| DPM-Solver | Fast | Excellent | 15-30 | Best overall option for most use cases |

### Choosing a Sampler

When using Stable Diffusion, select a sampler based on your priorities:

1. **For fastest generation**: Use DPM-Solver with 15-20 steps
2. **For highest quality**: Use DPM-Solver with 30-40 steps or PLMS with 70+ steps
3. **For deterministic results**: Use DDIM with `eta=0.0`

### Implementation in Scripts

When using the samplers in the entry point scripts (txt2img.py/img2img.py), the sampler is selected and configured as follows:

```python
# Example from usage in scripts
if opt.sampler == 'dpm_solver':
    sampler = DPMSolverSampler(model)
elif opt.sampler == 'ddim':
    sampler = DDIMSampler(model)
# ...additional samplers...

# Sampling
samples, _ = sampler.sample(
    S=opt.steps,
    batch_size=opt.n_samples,
    shape=shape,
    conditioning=c,
    unconditional_guidance_scale=opt.scale,
    unconditional_conditioning=uc,
)
```

Sources: [ldm/models/diffusion/dpm_solver/sampler.py:21-82](), [ldm/models/diffusion/ddim.py:56-111]()

## Advanced: Noise Schedules

All samplers rely on a "noise schedule" that determines how noise is added and removed during the diffusion process. Stable Diffusion supports several noise schedules:

```mermaid
flowchart LR
    subgraph "Noise Schedules"
        direction TB
        Linear["Linear Schedule<br>Simple, widely used"]
        Cosine["Cosine Schedule<br>Better for image data"]
        Discrete["Discrete Schedule<br>For pre-trained models"]
    end
    
    Schedules["make_beta_schedule()"] --> Linear
    Schedules --> Cosine
    NoiseScheduleVP["NoiseScheduleVP Class"] --> Discrete
    
    Linear --> Samplers["Sampling Methods"]
    Cosine --> Samplers
    Discrete --> Samplers
```

The noise schedule is defined during model training and is part of the model configuration. For pre-trained Stable Diffusion models, a discrete schedule derived from the alphas_cumprod parameter is used.

Sources: [ldm/modules/diffusionmodules/util.py:21-43](), [ldm/models/diffusion/dpm_solver/dpm_solver.py:6-124]()

---

# Page: UNet Architecture

# UNet Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)
- [ldm/modules/diffusionmodules/openaimodel.py](ldm/modules/diffusionmodules/openaimodel.py)
- [ldm/modules/encoders/modules.py](ldm/modules/encoders/modules.py)
- [ldm/modules/x_transformer.py](ldm/modules/x_transformer.py)
- [ldm/util.py](ldm/util.py)

</details>



This document explains the UNet architecture used in Stable Diffusion's diffusion model. The UNet serves as the backbone of the denoising process, taking noisy latent representations and progressively removing noise based on timestep and conditioning information. For information about how text is encoded and used for conditioning, see [Text Conditioning](#4.4). For details on the overall Latent Diffusion Model, see [Latent Diffusion Model](#4.1).

## Overview

The UNet in Stable Diffusion is a time-conditional U-shaped neural network that operates in the latent space. It predicts either the noise added to an image or directly the denoised output at each diffusion timestep. Its architecture combines a sequence of downsampling blocks, a middle block, and upsampling blocks with skip connections, incorporating both residual blocks and attention mechanisms.

```mermaid
flowchart TD
    subgraph "UNet Architecture"
        Input["Noisy Latent Input"] --> TimeEmbed["Time Embedding"]
        Input --> InputBlocks["Input Blocks (Downsampling)"]
        TimeEmbed --> InputBlocks
        
        InputBlocks --> MiddleBlock["Middle Block"]
        TimeEmbed --> MiddleBlock
        
        MiddleBlock --> OutputBlocks["Output Blocks (Upsampling)"]
        TimeEmbed --> OutputBlocks
        
        InputBlocks -.-> OutputBlocks
        
        OutputBlocks --> Out["Output Layer"]
        Out --> Output["Predicted Noise/Clean Latent"]
        
        TextCond["Text Conditioning"] --> CrossAttentionBlocks["Cross-Attention Layers"]
        CrossAttentionBlocks -.-> InputBlocks
        CrossAttentionBlocks -.-> MiddleBlock
        CrossAttentionBlocks -.-> OutputBlocks
    end
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:413-742]()

## Key Components

### 1. Time Embedding

Time embedding is a critical component that allows the UNet to condition its behavior on the diffusion timestep. This enables the model to apply different denoising strategies depending on the noise level.

```mermaid
flowchart LR
    timestep["Timestep t"] --> TimestepEmbed["timestep_embedding()"]
    TimestepEmbed --> MLP["MLP\n(2-layer network)"]
    MLP --> TimeEmbed["Time Embedding"]
```

The time embedding process:
1. Converts scalar timestep to a high-dimensional embedding using sinusoidal functions
2. Passes this embedding through a 2-layer MLP to get the final time embedding
3. This embedding is then used throughout the UNet to condition various blocks

Sources: [ldm/modules/diffusionmodules/openaimodel.py:506-511](), [ldm/modules/diffusionmodules/util.py:18-19]()

### 2. Building Blocks

The UNet architecture is composed of several key building blocks:

#### ResBlock (Residual Block)

The ResBlock is a fundamental component that helps with gradient flow and feature propagation:

```mermaid
flowchart LR
    subgraph "ResBlock"
        Input["Input x"] --> Norm1["Normalization"]
        Norm1 --> SiLU1["SiLU Activation"]
        SiLU1 --> Conv1["Convolution"]
        
        TimeEmb["Time Embedding"] --> SiLU2["SiLU Activation"]
        SiLU2 --> Linear["Linear Layer"]
        Linear --> Add1["Add/Scale-Shift"]
        
        Conv1 --> Add1
        Add1 --> Norm2["Normalization"]
        Norm2 --> SiLU3["SiLU Activation"]
        SiLU3 --> Dropout["Dropout"]
        Dropout --> Conv2["Convolution"]
        
        Input --> Skip["Skip Connection"]
        Conv2 --> Add2["Add"]
        Skip --> Add2
        Add2 --> Output["Output"]
    end
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:163-275]()

#### Attention Blocks

Attention blocks allow different spatial positions to attend to each other:

```mermaid
flowchart LR
    subgraph "AttentionBlock"
        Input["Input x"] --> Norm["Normalization"]
        Norm --> QKV["QKV Projection"]
        QKV --> Attention["Self-Attention"]
        Attention --> Proj["Projection"]
        
        Input --> Add["Add"]
        Proj --> Add
        Add --> Output["Output"]
    end
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:278-324]()

#### Spatial Transformer (Cross-Attention)

Spatial Transformers enable conditioning based on text embeddings via cross-attention:

```mermaid
flowchart LR
    subgraph "SpatialTransformer"
        Input["Input x"] --> Norm["Normalization"]
        Norm --> Proj["Projection"]
        
        Context["Context\n(Text Embeddings)"] --> CrossAttn["Cross-Attention"]
        Proj --> CrossAttn
        CrossAttn --> OutProj["Output Projection"]
        
        Input --> Add["Add"]
        OutProj --> Add
        Add --> Output["Output"]
    end
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:557-559](), [ldm/modules/attention.py]()

### 3. UNet Architecture Components

#### Downsampling (Input Blocks)

The downsampling path consists of a series of input blocks that progressively decrease spatial dimensions while increasing channel depth:

```mermaid
flowchart TD
    Input["Input Latent"] --> FirstConv["Initial Conv"]
    
    subgraph "Input Blocks (Downsampling)"
        FirstConv --> ResBlock1["ResBlock + Attention"]
        ResBlock1 --> ResBlock2["ResBlock + Attention"]
        ResBlock2 --> Downsample1["Downsample"]
        
        Downsample1 --> ResBlock3["ResBlock + Attention"]
        ResBlock3 --> ResBlock4["ResBlock + Attention"]
        ResBlock4 --> Downsample2["Downsample"]
        
        Downsample2 --> ResBlock5["ResBlock + Attention"]
        ResBlock5 --> ResBlock6["ResBlock + Attention"]
        ResBlock6 --> FinalDown["Final Features"]
    end
```

For each level of downsampling:
1. Multiple ResBlocks process features at the current resolution
2. Attention layers are added at specified resolutions 
3. Downsampling occurs via strided convolution or average pooling

Sources: [ldm/modules/diffusionmodules/openaimodel.py:516-587]()

#### Middle Block

The middle block processes the bottleneck representation:

```mermaid
flowchart LR
    Input["Bottleneck Features"] --> ResBlock1["ResBlock"]
    ResBlock1 --> Attention["Attention/SpatialTransformer"]
    Attention --> ResBlock2["ResBlock"]
    ResBlock2 --> Output["Middle Features"]
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:597-623]()

#### Upsampling (Output Blocks)

The upsampling path combines features from the downsampling path via skip connections:

```mermaid
flowchart TD
    Middle["Middle Features"] --> Cat1["Concatenate with Skip Connection"]
    
    subgraph "Output Blocks (Upsampling)"
        Cat1 --> ResBlock1["ResBlock + Attention"]
        ResBlock1 --> ResBlock2["ResBlock + Attention"]
        ResBlock2 --> Upsample1["Upsample"]
        
        Upsample1 --> Cat2["Concatenate with Skip Connection"]
        Cat2 --> ResBlock3["ResBlock + Attention"]
        ResBlock3 --> ResBlock4["ResBlock + Attention"]
        ResBlock4 --> Upsample2["Upsample"]
        
        Upsample2 --> Cat3["Concatenate with Skip Connection"]
        Cat3 --> ResBlock5["ResBlock + Attention"]
        ResBlock5 --> ResBlock6["ResBlock + Attention"]
        ResBlock6 --> FinalUp["Final Features"]
    end
    
    FinalUp --> OutLayer["Output Layer\n(Norm + SiLU + Conv)"]
```

The upsampling process mirrors the downsampling path:
1. Features from the corresponding level in the downsampling path are concatenated
2. Multiple ResBlocks process the combined features
3. Upsampling occurs via nearest-neighbor interpolation followed by convolution

Sources: [ldm/modules/diffusionmodules/openaimodel.py:626-686]()

### 4. Forward Pass

The UNet forward pass ties all components together:

```mermaid
sequenceDiagram
    participant I as Input
    participant T as Timestep
    participant C as Context(Text)
    participant M as Model
    participant O as Output
    
    I->>M: Noisy latent (x)
    T->>M: Timestep (t)
    C->>M: Context (text embeddings)
    
    Note over M: Embed timestep
    
    Note over M: Process through input blocks
    loop For each input block
        Note over M: Apply ResBlocks
        Note over M: Apply Attention/CrossAttention
        Note over M: Store features for skip connections
    end
    
    Note over M: Process through middle block
    
    Note over M: Process through output blocks
    loop For each output block
        Note over M: Concatenate with skip connection
        Note over M: Apply ResBlocks
        Note over M: Apply Attention/CrossAttention
    end
    
    Note over M: Final output layer
    
    M->>O: Predicted noise or denoised latent
```

Sources: [ldm/modules/diffusionmodules/openaimodel.py:710-742]()

## Configuration Parameters

The UNet architecture is highly configurable. Here are the key parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `image_size` | Size of input images | 64 (latent space) |
| `in_channels` | Number of input channels | 4 |
| `model_channels` | Base channel count | 320 |
| `out_channels` | Number of output channels | 4 |
| `num_res_blocks` | ResBlocks per downsampling level | 2 |
| `attention_resolutions` | Resolutions at which to apply attention | (4, 2, 1) |
| `dropout` | Dropout rate | 0.0 |
| `channel_mult` | Channel multiplier per level | (1, 2, 4, 8) |
| `conv_resample` | Use learned convolutions for sampling | True |
| `dims` | Dimensionality of the signal | 2 |
| `num_heads` | Number of attention heads | 8 |
| `num_head_channels` | Channels per attention head | 64 |
| `use_scale_shift_norm` | Use FiLM-like conditioning | True |
| `use_spatial_transformer` | Use CrossAttention for text conditioning | True |
| `transformer_depth` | Depth of transformer for cross-attention | 1 |
| `context_dim` | Dimension of context (text) embeddings | 768 or 1024 |

Sources: [ldm/modules/diffusionmodules/openaimodel.py:443-468]()

## Integration with Diffusion Process

The UNet model is integrated into the diffusion process through the `DiffusionWrapper` class which is initialized in the `DDPM` class.

```mermaid
flowchart TB
    subgraph "Diffusion Process Integration"
        DDPM["DDPM\n(Base diffusion class)"] --> DiffusionWrapper["DiffusionWrapper\n(Wraps UNet)"]
        DiffusionWrapper --> UNet["UNetModel"]
        
        Forward["Forward Pass\n(p_losses)"] --> ModelCall["model(x_noisy, t)"]
        ModelCall --> UNetForward["UNet Forward Pass"]
        UNetForward --> PredictedNoise["Predicted Noise/x0"]
        PredictedNoise --> Loss["Loss Calculation"]
        
        Sampling["Sampling\n(p_sample_loop)"] --> Denoise["Iterative Denoising"]
        Denoise --> UNetStep["UNet Step Prediction"]
        UNetStep --> AddNoise["Apply Noise Schedule"]
    end
```

The integration works as follows:
1. The DDPM class creates a DiffusionWrapper instance that wraps the UNet model
2. During training, noisy samples are generated and passed to the UNet
3. The UNet predicts either the noise or the clean sample depending on parameterization
4. During sampling, the UNet iteratively denoises latent representations

Sources: [ldm/models/diffusion/ddpm.py:44-116](), [ldm/models/diffusion/ddpm.py:231-265]()

## Conditioning Mechanisms

The UNet supports different conditioning mechanisms that determine how auxiliary information affects the diffusion process:

### Unconditional

In unconditional mode, the model depends only on the timestep without external conditioning.

### Concatenation-Based Conditioning

Conditioning data is directly concatenated with the input:

```mermaid
flowchart LR
    NoisyLatent["Noisy Latent"] --> Concat["Concatenate"]
    Condition["Condition Data"] --> Concat
    Concat --> UNet["UNet"]
```

### Cross-Attention Based Conditioning

Text embedding conditions the UNet through cross-attention layers:

```mermaid
flowchart LR
    NoisyLatent["Noisy Latent"] --> UNet["UNet with\nSpatial Transformers"]
    TextEmbeddings["Text Embeddings"] --> CrossAttn["Cross-Attention\nLayers"]
    CrossAttn -.-> UNet
```

Sources: [ldm/models/diffusion/ddpm.py:29-31](), [ldm/modules/diffusionmodules/openaimodel.py:557-559]()

## Performance Considerations

The UNet architecture includes several optimizations:

1. **Gradient Checkpointing**: Reduces memory usage during backpropagation by recomputing intermediate activations instead of storing them
2. **Resolution Scaling**: Operates in the latent space at reduced resolution (typically 64×64 for 512×512 images)
3. **Parameter Efficiency**: Uses attention mechanisms strategically at specific resolutions

Sources: [ldm/modules/diffusionmodules/openaimodel.py:315-316](), [ldm/modules/diffusionmodules/openaimodel.py:250-252]()

## Related Components

The UNet architecture works closely with several other components in the Stable Diffusion system:

1. **CLIP Text Encoder**: Provides context embeddings for cross-attention conditioning
2. **VAE Encoder/Decoder**: Converts between pixel space and the latent space where the UNet operates
3. **Diffusion Scheduler**: Defines the noise schedule and sampling algorithm for the diffusion process
4. **Conditioning Mechanisms**: Determines how text prompts influence the generation process

Sources: [ldm/modules/encoders/modules.py:137-162](), [ldm/models/diffusion/ddpm.py:424-469]()

---

# Page: Text Conditioning

# Text Conditioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [ldm/modules/diffusionmodules/openaimodel.py](ldm/modules/diffusionmodules/openaimodel.py)
- [ldm/modules/encoders/modules.py](ldm/modules/encoders/modules.py)
- [ldm/modules/x_transformer.py](ldm/modules/x_transformer.py)
- [ldm/util.py](ldm/util.py)

</details>



This document explains how text prompts are encoded and used to condition the image generation process in Stable Diffusion v1. Text conditioning is the mechanism that allows the model to generate images based on textual descriptions by translating natural language into representations that guide the diffusion process. For information about the overall architecture of the model, see [Model Architecture](#4), and for specifics about the UNet backbone, see [UNet Architecture](#4.3).

## 1. Overview of Text Conditioning

Text conditioning in Stable Diffusion v1 is a multi-stage process that converts text prompts into embeddings and then uses these embeddings to guide the diffusion process. The key components involved are:

1. A text encoder (CLIP ViT-L/14) that converts text into embeddings
2. A cross-attention mechanism that injects these text embeddings into the UNet backbone
3. A classifier-free guidance approach that balances adherence to the text prompt with image quality

```mermaid
flowchart LR
    subgraph "Text Processing"
        TextPrompt["Text Prompt"] --> Tokenizer["CLIP Tokenizer"]
        Tokenizer --> TextEncoder["CLIP Text Encoder"]
        TextEncoder --> TextEmbeddings["Text Embeddings"]
    end
    
    subgraph "Diffusion Process"
        TextEmbeddings --> CrossAttention["Cross-Attention Layers"]
        NoiseInput["Random Noise"] --> UNet["UNet Backbone"]
        CrossAttention --> UNet
        Timestep["Timestep"] --> UNet
        UNet --> Denoised["Denoised Latent"]
    end
    
    subgraph "Image Generation"
        Denoised --> Decoder["Decoder"]
        Decoder --> GeneratedImage["Generated Image"]
    end
```

Sources:
- [Stable_Diffusion_v1_Model_Card.md:94-96]()
- [ldm/modules/encoders/modules.py:137-162]()

## 2. Text Encoding

### 2.1 CLIP Text Encoder

Stable Diffusion v1 uses a pre-trained CLIP (Contrastive Language-Image Pre-training) ViT-L/14 text encoder to convert text prompts into embeddings. This encoder is frozen during training and inference, meaning its weights are not updated.

The `FrozenCLIPEmbedder` class implements this text encoder:

```mermaid
classDiagram
    class AbstractEncoder {
        +encode()
    }
    
    class FrozenCLIPEmbedder {
        -tokenizer: CLIPTokenizer
        -transformer: CLIPTextModel
        -device: str
        -max_length: int
        +freeze()
        +forward(text)
        +encode(text)
    }
    
    AbstractEncoder <|-- FrozenCLIPEmbedder
```

Sources:
- [ldm/modules/encoders/modules.py:137-162]()
- [Stable_Diffusion_v1_Model_Card.md:95]()

### 2.2 Tokenization Process

Before encoding, text prompts must be tokenized. The CLIP tokenizer converts text strings into token IDs that the model can process:

1. The text is split into tokens (words or subwords)
2. Special tokens are added (e.g., beginning/end tokens)
3. The sequence is padded or truncated to a fixed length (77 tokens by default)
4. Token IDs are converted to tensor format

```mermaid
flowchart LR
    Text["Text: 'a photo of a cat'"] --> Tokenizer["CLIPTokenizer"]
    Tokenizer --> TokenIDs["Token IDs"]
    TokenIDs --> PaddedSequence["Padded Sequence (77 tokens)"]
    PaddedSequence --> TensorFormat["Tensor Format"]
```

Sources:
- [ldm/modules/encoders/modules.py:152-155]()

### 2.3 Text Embedding Generation

The text embedding process:

1. Token IDs are processed by the CLIP transformer
2. The transformer outputs the final hidden states (embeddings)
3. These embeddings capture the semantic meaning of the text
4. The embeddings have dimensions `[batch_size, sequence_length, embedding_dim]`

Sources:
- [ldm/modules/encoders/modules.py:156-158]()
- [Stable_Diffusion_v1_Model_Card.md:95]()

## 3. Cross-Attention Mechanism

### 3.1 How Cross-Attention Works

Cross-attention is the mechanism that allows the UNet model to be conditioned on text embeddings. It works by:

1. Treating the UNet's features as queries
2. Using text embeddings as keys and values
3. Computing attention scores between UNet features and text embeddings
4. Using these attention scores to incorporate text information into the diffusion process

```mermaid
flowchart TB
    subgraph "Cross-Attention"
        TextEmb["Text Embeddings"] --> Keys["Keys (K)"]
        TextEmb --> Values["Values (V)"]
        UNetFeatures["UNet Features"] --> Queries["Queries (Q)"]
        
        Queries --> AttentionScores["Attention Scores = Q·K<sup>T</sup>/√d"]
        Keys --> AttentionScores
        
        AttentionScores --> Softmax["Softmax"]
        Softmax --> WeightedSum["Weighted Sum"]
        Values --> WeightedSum
        
        WeightedSum --> ConditionedFeatures["Conditioned Features"]
    end
```

Sources:
- [ldm/modules/diffusionmodules/openaimodel.py:557-559]()
- [ldm/modules/x_transformer.py:215-367]()

### 3.2 Implementation in Spatial Transformer

In the Stable Diffusion codebase, cross-attention is implemented via the `SpatialTransformer` module, which is integrated into the UNet architecture. This module:

1. Applies normalization to the input features
2. Reshapes the features for attention computation
3. Uses the `Attention` class to perform cross-attention with text embeddings
4. Reshapes and projects the result back to the original feature space

```mermaid
classDiagram
    class UNetModel {
        +forward(x, timesteps, context)
    }
    
    class SpatialTransformer {
        +transformer_blocks
        +forward(x, context)
    }
    
    class Attention {
        +to_q
        +to_k
        +to_v
        +forward(x, context)
    }
    
    UNetModel --> SpatialTransformer : uses
    SpatialTransformer --> Attention : contains
```

Sources:
- [ldm/modules/diffusionmodules/openaimodel.py:557-559]()
- [ldm/modules/attention.py]() (referenced but not shown in the provided files)
- [ldm/modules/x_transformer.py:215-367]()

## 4. Text-Guided Diffusion Process

### 4.1 Integration with Latent Diffusion

Text conditioning integrates with the latent diffusion process as follows:

1. Random noise is sampled in the latent space
2. At each denoising step:
   - The UNet predicts the noise to remove
   - Cross-attention layers inject text information to guide this prediction
   - The noise prediction is influenced by the text embeddings
3. This guided denoising gradually transforms noise into a latent representation that matches the text description
4. The decoder finally converts the latent representation to an image

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant TextEncoder
    participant DiffusionModel
    participant Decoder
    
    User->>Tokenizer: "a photo of a cat"
    Tokenizer->>TextEncoder: TokenIDs
    TextEncoder->>DiffusionModel: Text Embeddings
    
    loop Denoising Steps
        DiffusionModel->>DiffusionModel: 1. Predict noise via UNet
        DiffusionModel->>DiffusionModel: 2. Apply text conditioning via cross-attention
        DiffusionModel->>DiffusionModel: 3. Denoise one step
    end
    
    DiffusionModel->>Decoder: Denoised Latent
    Decoder->>User: Generated Image
```

Sources:
- [Stable_Diffusion_v1_Model_Card.md:91-96]()
- [ldm/modules/diffusionmodules/openaimodel.py:710-742]()

### 4.2 Classifier-Free Guidance

Stable Diffusion v1 uses classifier-free guidance (CFG) to enhance text-to-image alignment:

1. During training, text conditioning is randomly dropped 10% of the time to teach the model unconditional generation
2. During inference, both conditional and unconditional predictions are generated
3. These predictions are combined using a guidance scale parameter (w):
   - `prediction = unconditional_prediction + w * (conditional_prediction - unconditional_prediction)`
4. Higher guidance scale values increase adherence to the text prompt but may reduce image diversity and quality

Sources:
- [Stable_Diffusion_v1_Model_Card.md:105-106]()

## 5. Technical Implementation Details

### 5.1 Text Encoder Architecture

The CLIP text encoder architecture:

```mermaid
flowchart TD
    Input["Input Tokens"] --> Embedding["Token Embedding"]
    Embedding --> PosEmb["Positional Embedding"]
    PosEmb --> Transformer["Transformer Encoder"]
    
    subgraph "Transformer Layers"
        SelfAttention["Self-Attention"]
        FeedForward["Feed Forward Network"]
        LayerNorm1["Layer Normalization"]
        LayerNorm2["Layer Normalization"]
        
        LayerNorm1 --> SelfAttention
        SelfAttention --> Add1["Residual Add"]
        Add1 --> LayerNorm2
        LayerNorm2 --> FeedForward
        FeedForward --> Add2["Residual Add"]
    end
    
    Transformer --> LastHidden["Last Hidden State"]
    LastHidden --> TextEmbedding["Text Embedding"]
```

Sources:
- [ldm/modules/encoders/modules.py:137-162]()
- [ldm/modules/x_transformer.py:548-640]()

### 5.2 Attention Implementation

The attention mechanism in Stable Diffusion's transformer implementation:

```mermaid
classDiagram
    class Attention {
        -scale
        -heads
        -to_q
        -to_k
        -to_v
        -dropout
        +forward(x, context)
    }
    
    class QKVAttentionLegacy {
        -n_heads
        +forward(qkv)
    }
    
    class QKVAttention {
        -n_heads
        +forward(qkv)
    }
    
    Attention --> QKVAttentionLegacy : may use
    Attention --> QKVAttention : may use
```

Sources:
- [ldm/modules/x_transformer.py:215-367]()
- [ldm/modules/diffusionmodules/openaimodel.py:347-410]()

### 5.3 UNet Integration

The UNet model integrates text conditioning through spatial transformers that are applied at multiple resolutions:

```mermaid
flowchart TD
    Input["Input Latent"] --> InputBlocks["Input Blocks"]
    TextEmbeddings["Text Embeddings"] --> CrossAttn["Cross-Attention via SpatialTransformer"]
    
    subgraph "UNet Architecture"
        InputBlocks --> MiddleBlock["Middle Block"]
        MiddleBlock --> OutputBlocks["Output Blocks"]
        
        CrossAttn --> InputBlocks
        CrossAttn --> MiddleBlock
        CrossAttn --> OutputBlocks
    end
    
    OutputBlocks --> Output["Output Latent"]
```

Sources:
- [ldm/modules/diffusionmodules/openaimodel.py:557-559]()
- [ldm/modules/diffusionmodules/openaimodel.py:710-742]()

## 6. Practical Considerations

### 6.1 Text Prompt Engineering

The effectiveness of text conditioning depends on the quality of text prompts:

| Prompt Type | Characteristics | Example |
|-------------|----------------|---------|
| Simple | Basic description | "a photo of a cat" |
| Detailed | Specific attributes | "a photo of a Siamese cat with blue eyes sitting on a red couch" |
| Styled | Artistic direction | "a watercolor painting of a cat in the style of Monet" |
| Complex | Multiple elements | "a cat and a dog playing in a garden with flowers and a fountain" |

### 6.2 Limitations of Text Conditioning

Text conditioning in Stable Diffusion v1 has several limitations:

1. Limited compositional understanding (e.g., "a red cube on top of a blue sphere")
2. Inability to render legible text
3. English-centric training that reduces effectiveness with other languages
4. Cultural and demographic biases inherited from training data
5. Limited context window (77 tokens) restricts prompt length

Sources:
- [Stable_Diffusion_v1_Model_Card.md:60-79]()

### 6.3 Text Encoder Parameters

The CLIP ViT-L/14 text encoder has the following specifications:

| Parameter | Value |
|-----------|-------|
| Model Type | Vision Transformer (ViT) |
| Version | Large/14 |
| Embedding Dimension | 768 |
| Transformer Layers | 12 |
| Attention Heads | 12 |
| Maximum Sequence Length | 77 tokens |
| Vocabulary Size | 49,408 tokens |
| Model Status | Frozen (not trained) |

Sources:
- [ldm/modules/encoders/modules.py:140-145]()
- [Stable_Diffusion_v1_Model_Card.md:95]()

## 7. Summary

Text conditioning is the core mechanism that enables Stable Diffusion to generate images from text descriptions. It works by:

1. Encoding text prompts into embeddings using a frozen CLIP ViT-L/14 text encoder
2. Injecting these embeddings into the diffusion process via cross-attention in the UNet
3. Using classifier-free guidance to balance text adherence with image quality

This approach allows the model to understand and visualize a wide range of concepts described in natural language, making it a powerful tool for creative applications and content generation.

---

# Page: Configuration Reference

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

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)
- [main.py](main.py)

</details>



## Purpose and Scope

This guide provides technical information for developers who want to extend, modify, or understand the implementation details of Stable Diffusion. It covers the project structure, core components, training pipeline, and guidance for customizing the model. For basic usage instructions, see [Usage Guide](#3) and for details on the model architecture itself, see [Model Architecture](#4).

## Project Structure

Stable Diffusion is organized with a clear structure to separate different components of the system. Understanding this organization is essential for developers looking to extend or modify the model.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["Root Directory"] --> Scripts["scripts/"]
        Root --> LDM["ldm/"]
        Root --> Configs["configs/"]
        Root --> Assets["assets/"]
        Root --> Models["models/"]
        
        Scripts --> txt2img["txt2img.py"]
        Scripts --> img2img["img2img.py"]
        
        LDM --> Models_LDM["models/"]
        LDM --> Modules["modules/"]
        LDM --> Data["data/"]
        
        Models_LDM --> Diffusion["diffusion/"]
        Diffusion --> ddpm["ddpm.py"]
        Diffusion --> ddim["ddim.py"]
        Diffusion --> dpm_solver["dpm_solver/"]
        
        Modules --> DiffusionModules["diffusionmodules/"]
        Modules --> Encoders["encoders/"]
        
        Configs --> LatentDiffusion["latent-diffusion/"]
    end
```

Sources: [README.md:1-52](), [ldm/models/diffusion/ddpm.py:1-33]()

### Key Directories

| Directory | Purpose |
|-----------|---------|
| `scripts/` | Contains entry point scripts for image generation (`txt2img.py`, `img2img.py`) |
| `ldm/` | Core implementation of Latent Diffusion Models |
| `ldm/models/` | Model implementations including diffusion models |
| `ldm/modules/` | Building blocks like UNet, attention, etc. |
| `ldm/data/` | Dataset handling code |
| `configs/` | Configuration files for model variants |
| `models/` | Directory for storing model checkpoints |

The repository follows a modular design, making it possible to extend different parts of the system independently.

## Core Components and Architecture

Stable Diffusion is built on a hierarchical class structure that implements the diffusion model framework. Understanding these classes and their relationships is crucial for extending the model.

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +p_sample_loop()
        +q_sample()
        +p_losses()
    }
    
    class LatentDiffusion {
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +sample()
    }
    
    class DiffusionWrapper {
        +forward()
    }
    
    class Sampler {
        +sample()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    LatentDiffusion ..> DiffusionWrapper: uses
    LatentDiffusion ..> Sampler: uses
    Sampler <|-- DDIMSampler
    Sampler <|-- PLMSSampler
```

Sources: [ldm/models/diffusion/ddpm.py:44-424](), [ldm/models/diffusion/ddpm.py:1395-1421]()

### Key Classes

1. **DDPM** (`ldm/models/diffusion/ddpm.py`): Base class implementing the Denoising Diffusion Probabilistic Model. It extends PyTorch Lightning's `LightningModule` and provides:
   - Noise scheduling management via `register_schedule()`
   - Forward and reverse diffusion processes
   - Loss computation for training

2. **LatentDiffusion** (`ldm/models/diffusion/ddpm.py`): The main class implementing Stable Diffusion, extending DDPM to work in latent space:
   - Encoding/decoding between pixel and latent space
   - Conditioning mechanisms (text, image, etc.)
   - Sampling interfaces

3. **DiffusionWrapper** (`ldm/models/diffusion/ddpm.py`): Wraps the UNet model and handles conditional inputs according to the conditioning key (concat, cross-attention, etc.).

4. **Samplers**: Various sampling algorithms are implemented as separate classes (DDIM, PLMS, DPM-Solver), each with specialized sampling strategies.

Sources: [ldm/models/diffusion/ddpm.py:424-1393]()

## Development Workflow

### Setting Up Development Environment

To set up a development environment:

1. Clone the repository:
```bash
git clone https://github.com/CompVis/stable-diffusion.git
cd stable-diffusion
```

2. Create and activate the conda environment:
```bash
conda env create -f environment.yaml
conda activate ldm
```

3. Install the package in development mode:
```bash
pip install -e .
```

Sources: [README.md:22-38]()

### Modifying the Model

When extending or modifying the model, focus on these common extension points:

1. **New Conditioning Methods**: Extend `LatentDiffusion` and modify the `get_learned_conditioning()` method.

2. **Custom Samplers**: Create a new sampler class implementing the sampling interface, following the pattern in existing samplers like `DDIMSampler`.

3. **UNet Architecture Changes**: Modify the UNet architecture in the `ldm/modules/diffusionmodules` directory.

4. **Custom Training Objectives**: Override the `p_losses()` method in `LatentDiffusion` or `DDPM`.

## Training Pipeline

Stable Diffusion uses PyTorch Lightning for its training pipeline, making it relatively easy to customize the training process.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration Loading"] --> ModelInit["Model Initialization"]
        ModelInit --> DataInit["Data Module Setup"]
        DataInit --> Train["Training Loop"]
        Train --> Checkpoint["Checkpointing"]
        
        Callbacks["Callbacks"] --> |"Logging,\nVisualization"| Train
        Train --> Validation["Validation"]
        Validation --> |"Feedback"| Train
    end
    
    subgraph "Config System"
        YAMLConfig["YAML Config Files"] --> CLIOverrides["CLI Parameter Overrides"]
        CLIOverrides --> MergedConfig["Final Configuration"]
        MergedConfig --> Config
    end
```

Sources: [main.py:418-459](), [main.py:513-569]()

### Configuration System

Stable Diffusion uses a hierarchical configuration system based on OmegaConf, allowing for flexible model configuration:

1. **Base Configs**: YAML files in the `configs/` directory define base model configurations.
2. **Command-line Overrides**: Parameters can be overridden via command line arguments.
3. **Configuration Merging**: Multiple configuration files can be merged in order.

Example structure of a configuration:

```yaml
model:
  base_learning_rate: 1.0e-4
  target: ldm.models.diffusion.ddpm.LatentDiffusion
  params:
    linear_start: 0.0015
    linear_end: 0.0195
    ...
```

Sources: [main.py:513-517](), [main.py:425-458]()

### Training a Model

To train or fine-tune a model:

1. Prepare your configuration file specifying model architecture, dataset, and training parameters.
2. Run the training script:

```bash
python main.py --base configs/your-config.yaml -t --gpus 0,1
```

The training script supports various options including:
- `--base`: Path to the base configuration file(s)
- `-t`/`--train`: Enable training mode
- `--gpus`: Specify GPUs to use
- `--scale_lr`: Scale learning rate based on batch size and GPUs

Sources: [main.py:717-724](), [main.py:36-122]()

### Checkpointing and Logging

The training pipeline includes:

1. **Checkpointing**: Automatic saving of model checkpoints based on a monitored metric.
2. **Logging**: Support for TensorBoard and WandB logging.
3. **Image Visualization**: Periodic generation of sample images during training.

Checkpoints are saved in the `logs/{run_name}/checkpoints/` directory.

Sources: [main.py:569-613](), [main.py:289-392]()

## Extending the Model

### Adding a New Sampler

To implement a new sampling method:

1. Create a new sampler class that implements the required interface (`sample()` method).
2. Integrate it with `LatentDiffusion` by calling it from the appropriate methods.

Example skeleton for a custom sampler:

```python
class CustomSampler:
    def __init__(self, model):
        self.model = model
        
    def sample(self, S, batch_size, shape, conditioning, **kwargs):
        # Implementation of your sampling algorithm
        return samples, intermediates
```

### Implementing Custom Conditioning

To add a new conditioning method:

1. Modify the `get_learned_conditioning()` method in `LatentDiffusion`.
2. Update the `forward()` method in `DiffusionWrapper` to handle the new conditioning type.
3. Update the UNet model if necessary to process the new conditioning information.

Sources: [ldm/models/diffusion/ddpm.py:551-562](), [ldm/models/diffusion/ddpm.py:1402-1420]()

## Safety Features

Stable Diffusion implements two key safety features that developers should be aware of:

1. **Safety Checker**: A classifier that filters outputs that may contain NSFW content.
2. **Invisible Watermarking**: A system that embeds an invisible watermark in generated images.

These features are integrated in the sampling scripts (`txt2img.py` and `img2img.py`).

```mermaid
flowchart LR
    subgraph "Safety Pipeline"
        GeneratedImg["Generated Image"] --> SafetyChecker["Safety Checker"]
        SafetyChecker --> |"Safe"| Watermarker["Watermarker"]
        SafetyChecker --> |"Unsafe"| FilteredImg["Filtered Image"]
        Watermarker --> FinalOutput["Final Output"]
    end
```

Sources: [README.md:86-91]()

### Working with Safety Features

When developing new extensions or modifications:

1. Maintain the safety checker integration for responsible AI deployment.
2. Use the safety checker during inference by passing the generated images through it.
3. Consider watermarking generated content to maintain traceability.

The safety checker can be disabled for specific research purposes, but it's recommended to keep it enabled for any public-facing applications.

## Debugging and Troubleshooting

When debugging the model:

1. Enable debug mode with the `--debug` flag which activates post-mortem debugging.
2. Use logging at different verbosity levels to track the model's behavior.
3. Check compatibility between model checkpoints and your code version.

Sources: [main.py:85-93](), [main.py:726-731]()

## Contribution Guidelines

When contributing to Stable Diffusion:

1. Follow the existing code style and architecture patterns.
2. Add tests for new functionality.
3. Document your changes thoroughly.
4. Ensure backward compatibility with existing model checkpoints when possible.

By following these guidelines, you can effectively extend and modify the Stable Diffusion model for your specific needs while maintaining compatibility with the core codebase.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ldm/models/diffusion/ddpm.py](ldm/models/diffusion/ddpm.py)
- [main.py](main.py)
- [scripts/download_first_stages.sh](scripts/download_first_stages.sh)
- [scripts/download_models.sh](scripts/download_models.sh)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Stable Diffusion codebase organization, detailing the directory structure, key files, and relationships between components. It serves as a guide for developers who want to navigate, modify, or extend the codebase. For information about the model architecture itself, see [Model Architecture](#4), and for information about the training pipeline, see [Training Pipeline](#6.2).

## Repository Overview

The Stable Diffusion repository is organized around a core Latent Diffusion Model implementation with supporting components for training, inference, and configuration.

```mermaid
graph TD
    Root["Repository Root"]

    Root --> Scripts["scripts/"]
    Root --> LDM["ldm/"]
    Root --> Configs["configs/"]
    Root --> Model["models/"]
    Root --> Static["assets/"]
    Root --> Env["environment.yaml"]
    Root --> Main["main.py"]
    Root --> README["README.md"]

    Scripts --> InferenceScripts["Inference Scripts (txt2img.py, img2img.py)"]
    Scripts --> UtilityScripts["Utility Scripts (download_models.sh, download_first_stages.sh)"]
    
    LDM --> LDMModels["models/"]
    LDM --> LDMModules["modules/"]
    LDM --> LDMData["data/"]
    LDM --> LDMUtil["util.py"]
    
    Configs --> ModelConfigs["Model Configurations (.yaml)"]
    
    Model --> PretrainedDir["Pre-trained Model Directory"]
    
    LDMModels --> DiffusionModels["diffusion/"]
    LDMModels --> Autoencoder["autoencoder.py"]
    
    LDMModules --> Encoders["encoders/"]
    LDMModules --> DiffusionModules["diffusionmodules/"]
    
    DiffusionModels --> DDPM["ddpm.py"]
    DiffusionModels --> DDIM["ddim.py"]
    DiffusionModels --> DPMSolver["dpm_solver/"]
    
    class Root,LDM,Scripts,DiffusionModels emphasis
```

Sources: [main.py](), [ldm/models/diffusion/ddpm.py](), [scripts/download_models.sh](), [scripts/download_first_stages.sh]()

## Directory Structure

### scripts/

The `scripts/` directory contains executable files for inference, model downloading, and utility functions.

Key files:
- `txt2img.py`: Script for generating images from text prompts
- `img2img.py`: Script for modifying existing images using text prompts
- `download_models.sh`: Downloads pre-trained models from remote servers
- `download_first_stages.sh`: Downloads pre-trained first stage models (autoencoders)

### ldm/ (Latent Diffusion Models)

This is the main package containing the core model implementation and supporting modules.

Subdirectories:
- `models/`: Contains model implementations
  - `diffusion/`: Contains diffusion model implementations (DDPM, DDIM, etc.)
  - `autoencoder.py`: Autoencoder models implementation
- `modules/`: Contains modular components used by the models
  - `diffusionmodules/`: Components specific to diffusion models
  - `encoders/`: Text and image encoders
  - `ema.py`: Exponential Moving Average implementation for model weights
- `data/`: Data loading and preprocessing utilities

### configs/

Contains YAML configuration files for different model variants and training setups. These files define model architecture, training parameters, and dataset configurations.

### models/

Directory structure for storing downloaded pre-trained models. The download scripts place models in this directory in an organized manner.

```mermaid
graph TD
    Models["models/"]
    FirstStage["models/first_stage_models/"]
    LDMModels["models/ldm/"]
    
    Models --> FirstStage
    Models --> LDMModels
    
    FirstStage --> KLf8["kl-f8/"]
    FirstStage --> KLf16["kl-f16/"]
    FirstStage --> VQf4["vq-f4/"]
    FirstStage --> OtherAutoencoders["..."]
    
    LDMModels --> Text2Img["text2img256/"]
    LDMModels --> Inpainting["inpainting_big/"]
    LDMModels --> Celeba["celeba256/"]
    LDMModels --> OtherModels["..."]
```

Sources: [scripts/download_models.sh](), [scripts/download_first_stages.sh]()

## Core Components

### Main Training Pipeline

The main training pipeline is implemented in `main.py`, which orchestrates the training process using PyTorch Lightning.

Key components:
- `DataModuleFromConfig`: Handles dataset loading and preparation
- `SetupCallback`: Manages setup of training environment
- `ImageLogger`: Logs generated images during training
- Command-line interface for specifying configuration files and training parameters

### Diffusion Model Implementation

The core diffusion model implementation is found in `ldm/models/diffusion/ddpm.py`. This file contains the following key classes:

1. `DDPM`: Base class for denoising diffusion probabilistic models, extends `pl.LightningModule`
   - Implements the basic diffusion model with Gaussian noise
   - Handles the forward and backward processes
   - Provides sampling methods

2. `LatentDiffusion`: Extends `DDPM` to operate in a compressed latent space
   - Implements latent diffusion models as described in the paper
   - Handles conditioning (text, image, etc.)
   - Manages first stage model (autoencoder) for encoding/decoding to/from latent space

```mermaid
classDiagram
    class LightningModule {
        +training_step()
        +validation_step()
        +configure_optimizers()
    }
    
    class DDPM {
        +register_schedule()
        +p_sample_loop()
        +q_sample()
        +p_losses()
        +sample()
    }
    
    class LatentDiffusion {
        +encode_first_stage()
        +decode_first_stage()
        +get_learned_conditioning()
        +apply_model()
    }
    
    class Sampler {
        +sample()
    }
    
    class DDIMSampler {
        +sample()
        +p_sample_ddim()
    }
    
    class PLMSSampler {
        +sample()
    }
    
    LightningModule <|-- DDPM
    DDPM <|-- LatentDiffusion
    Sampler <|.. DDIMSampler
    Sampler <|.. PLMSSampler
    
    LatentDiffusion --> DDIMSampler: uses
    LatentDiffusion --> PLMSSampler: uses
```

Sources: [ldm/models/diffusion/ddpm.py:44-422](), [ldm/models/diffusion/ddpm.py:424-1020]()

## Code Organization Patterns

The codebase follows several organizational patterns:

1. **Configuration-driven instantiation**: Components are instantiated from configuration files, allowing for flexible model composition.

2. **PyTorch Lightning**: Uses PyTorch Lightning for training organization, making the code cleaner and more modular.

3. **Inheritance hierarchy**: Models follow a clear inheritance hierarchy, with base classes providing common functionality.

4. **Component separation**: The codebase separates different components (models, modules, data, etc.) into distinct directories.

### Configuration to Code Flow

```mermaid
flowchart TD
    Config["YAML Configuration File"]
    Instantiate["instantiate_from_config()"]
    Model["Model Instance"]
    Data["Data Module"]
    
    Config --> MainScript["main.py"]
    MainScript --> Instantiate
    Instantiate --> Model
    Instantiate --> Data
    
    Model --> DDPM["DDPM/LatentDiffusion"]
    DDPM --> UNet["UNet Model"]
    DDPM --> FirstStage["First Stage Model\n(Autoencoder)"]
    DDPM --> CondStage["Conditioning Stage\n(Text Encoder)"]
```

Sources: [main.py:534-536](), [ldm/models/diffusion/ddpm.py:503-508](), [ldm/models/diffusion/ddpm.py:509-528]()

## Entry Points

### Training

The main entry point for training is `main.py`, which loads configurations and sets up the training process.

```
python main.py --base configs/latent-diffusion/[config].yaml -t --gpus 0,1,2,3
```

### Inference

For inference, the main scripts are:

1. `scripts/txt2img.py`: Generate images from text prompts
2. `scripts/img2img.py`: Modify existing images using text prompts

## Model Organization

The diffusion model implementation follows a layered architecture:

```mermaid
graph TD
    subgraph "Model Hierarchy"
        LatentDiffusion["LatentDiffusion\n(ldm/models/diffusion/ddpm.py)"]
        DDPM["DDPM\n(ldm/models/diffusion/ddpm.py)"]
        LightningModule["LightningModule\n(pytorch_lightning)"]
        
        LightningModule --> DDPM
        DDPM --> LatentDiffusion
    end
    
    subgraph "Model Components"
        LatentDiffusion --> FirstStageModel["First Stage Model\n(Autoencoder)"]
        LatentDiffusion --> CondStageModel["Conditioning Stage Model\n(CLIP Text Encoder)"]
        LatentDiffusion --> DiffusionModel["UNet Model\n(Noise Predictor)"]
        
        FirstStageModel --> VQModel["VQ Model"]
        FirstStageModel --> KLModel["KL Autoencoder"]
        
        CondStageModel --> CLIP["CLIP Text Encoder"]
        CondStageModel --> ClassEmbed["Class Embedding"]
    end
    
    subgraph "Sampling Strategies"
        LatentDiffusion --> DDIMSampler["DDIM Sampler\n(ldm/models/diffusion/ddim.py)"]
        LatentDiffusion --> PLMSSampler["PLMS Sampler"]
        LatentDiffusion --> DPMSolver["DPM-Solver"]
    end
```

Sources: [ldm/models/diffusion/ddpm.py:44-422](), [ldm/models/diffusion/ddpm.py:424-528]()

## Key Configuration Files

The `configs/` directory contains YAML configuration files that define:

1. Model architecture parameters
2. Training parameters
3. Dataset configurations
4. Optimizer settings

These configuration files follow a hierarchical structure where base configurations can be extended and modified.

## Development Resources

Key files for developers to understand:

| Component | Primary File | Purpose |
|-----------|--------------|---------|
| Base Diffusion Model | `ldm/models/diffusion/ddpm.py` | Core implementation of diffusion process |
| Latent Diffusion | `ldm/models/diffusion/ddpm.py` (LatentDiffusion class) | Implementation of latent diffusion model |
| DDIM Sampler | `ldm/models/diffusion/ddim.py` | DDIM sampling strategy |
| Autoencoder | `ldm/models/autoencoder.py` | First stage models (VQ, KL) |
| Training Pipeline | `main.py` | Main training script and utilities |
| Text-to-Image | `scripts/txt2img.py` | Text-to-image generation script |
| Image-to-Image | `scripts/img2img.py` | Image modification script |

Sources: [ldm/models/diffusion/ddpm.py](), [main.py]()

## Model Dependencies

```mermaid
graph TD
    User["User Input"] --> Scripts["txt2img.py/img2img.py"]
    
    Scripts --> LatentDiffusion["LatentDiffusion"]
    
    LatentDiffusion --> FirstStage["First Stage Model\n(Autoencoder)"]
    LatentDiffusion --> CondStage["Conditioning Stage\n(CLIP)"]
    LatentDiffusion --> DiffusionBackbone["UNet Backbone"]
    LatentDiffusion --> Sampler["Sampler\n(DDIM/PLMS/DPM-Solver)"]
    
    FirstStage --> Encoder["Encoder"]
    FirstStage --> Decoder["Decoder"]
    
    CondStage --> TextEncoder["Text Encoder"]
    
    DiffusionBackbone --> InputBlocks["Input Blocks"]
    DiffusionBackbone --> MiddleBlock["Middle Block"]
    DiffusionBackbone --> OutputBlocks["Output Blocks"]
```

Sources: [ldm/models/diffusion/ddpm.py:424-528](), [ldm/models/diffusion/ddpm.py:543-550]()

## Summary

The Stable Diffusion codebase follows a modular, configuration-driven design centered around the core Latent Diffusion Model implementation. Understanding the project structure is key to effectively navigating, modifying, or extending the codebase. The repository is organized into distinct modules for diffusion models, autoencoders, conditioning mechanisms, and sampling strategies, with utilities for training and inference.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Stable_Diffusion_v1_Model_Card.md](Stable_Diffusion_v1_Model_Card.md)
- [main.py](main.py)

</details>



This document outlines the training pipeline for Stable Diffusion v1, explaining how to train or fine-tune the model from scratch. It covers training data preparation, configuration setup, and the execution of training runs. For information about the model architecture, see [Model Architecture](#4).

## 1. Training Pipeline Overview

The Stable Diffusion training pipeline is built on PyTorch Lightning and utilizes a two-stage approach:

1. **Autoencoder Training**: First, the autoencoder (VAE) component is trained to compress images into a latent space and reconstruct them.
2. **Latent Diffusion Training**: Then, the diffusion model is trained in the compressed latent space using text conditioning.

The entry point for training is `main.py`, which orchestrates the loading of configurations, model initialization, data preparation, and training execution.

```mermaid
flowchart TD
    subgraph "Training Pipeline"
        Config["Configuration Files"] --> Main["main.py"]
        Main --> DataPrep["Data Preparation"]
        Main --> ModelInit["Model Initialization"]
        Main --> TrainLoop["Training Loop"]
        
        DataPrep --> DatasetLoad["Load Dataset\n(LAION-5B/subsets)"]
        ModelInit --> ModelComponents["Initialize Model\nComponents"]
        
        TrainLoop --> Logging["Logging\n(Images, Metrics)"]
        TrainLoop --> Checkpointing["Model\nCheckpointing"]
        TrainLoop --> Validation["Validation"]
    end
```

Sources: [main.py:418-742](), [Stable_Diffusion_v1_Model_Card.md:83-113]()

## 2. Configuration System

Training relies on YAML configuration files to define model architecture, datasets, optimization parameters, and training settings. The configuration system uses OmegaConf for flexibility and hierarchical organization.

```mermaid
flowchart TD
    subgraph "Configuration System"
        CLI["Command Line\nArguments"] --> ConfigMerge["Configuration\nMerging"]
        BaseConfigs["Base Config Files\n(YAML)"] --> ConfigMerge
        ConfigMerge --> FinalConfig["Final Configuration"]
        
        FinalConfig --> ModelConfig["Model Configuration"]
        FinalConfig --> DataConfig["Data Configuration"]
        FinalConfig --> TrainerConfig["Trainer Configuration"]
        FinalConfig --> CallbackConfig["Callbacks Configuration"]
    end
```

Configuration files specify:
- Model architecture and parameters
- Dataset paths and preprocessing
- Training hyperparameters (learning rate, batch size)
- Logging and checkpoint settings

Example command to start training:

```bash
python main.py --base configs/latent-diffusion/path-to-config.yaml -t --gpus 0,1,2,3
```

Sources: [main.py:124-132](), [main.py:512-520]()

## 3. Data Pipeline

The data pipeline handles loading, preprocessing, and batching of training data.

### 3.1 Dataset Configuration

Datasets are configured in YAML files and instantiated through the `DataModuleFromConfig` class. The system supports various dataset types, including iterable datasets for large-scale training.

```mermaid
classDiagram
    class DataModuleFromConfig {
        +batch_size
        +dataset_configs
        +prepare_data()
        +setup()
        +_train_dataloader()
        +_val_dataloader()
        +_test_dataloader()
    }
    
    class WrappedDataset {
        +data
        +__len__()
        +__getitem__()
    }
    
    class Txt2ImgIterableBaseDataset {
        +sample_ids
        +num_records
        +valid_ids
    }
    
    DataModuleFromConfig --> WrappedDataset: wraps
    DataModuleFromConfig --> Txt2ImgIterableBaseDataset: supports
```

Sources: [main.py:132-237]()

### 3.2 Training Data

The original Stable Diffusion model was trained on:
1. LAION-2B-en: English subset of LAION-5B 
2. LAION-high-resolution: 170M examples with resolution ≥ 1024x1024
3. LAION-aesthetics v2 5+: Filtered subset with aesthetics score > 5.0

Each dataset is loaded with specific filtering parameters and transforms appropriate for the training stage.

Sources: [Stable_Diffusion_v1_Model_Card.md:85-89](), [Stable_Diffusion_v1_Model_Card.md:99-106]()

## 4. Training Execution

### 4.1 Training Initialization

The training process is initiated through PyTorch Lightning's `Trainer` class, which handles distributed training, checkpointing, and logging.

```mermaid
flowchart TD
    subgraph "Training Initialization"
        CLI["Command Line\nArguments"] --> ConfigSetup["Configuration\nSetup"]
        ConfigSetup --> ModelSetup["Model Setup"]
        ConfigSetup --> DataModuleSetup["DataModule Setup"]
        ConfigSetup --> TrainerSetup["Trainer Setup"]
        
        ModelSetup --> TrainerFit["trainer.fit()"]
        DataModuleSetup --> TrainerFit
        TrainerSetup --> TrainerFit
        
        TrainerFit --> TrainingLoop["Training Loop"]
    end
```

The system scales learning rates based on batch size, number of GPUs, and gradient accumulation steps:

```
learning_rate = accumulate_grad_batches * num_gpus * batch_size * base_lr
```

Sources: [main.py:673-694](), [main.py:716-724]()

### 4.2 Callbacks and Monitoring

Training is monitored through several callbacks:

1. **SetupCallback**: Creates log directories and saves configurations
2. **ImageLogger**: Periodically logs generated images during training
3. **ModelCheckpoint**: Saves model checkpoints based on specified metrics
4. **LearningRateMonitor**: Tracks learning rate changes
5. **CUDACallback**: Monitors GPU memory usage and training time

Sources: [main.py:240-415](), [main.py:592-657]()

### 4.3 Training Parameters

The original Stable Diffusion training used the following parameters:

| Parameter | Value |
|-----------|-------|
| Hardware | 32 x 8 x A100 GPUs |
| Optimizer | AdamW |
| Gradient Accumulations | 2 |
| Effective Batch Size | 2048 (32 x 8 x 2 x 4) |
| Learning Rate | 0.0001 (with 10,000 step warmup) |
| First Stage Training | 237k steps at 256x256 + 194k steps at 512x512 |
| Final Stage Training | Additional steps with 10% text conditioning dropout |

Sources: [Stable_Diffusion_v1_Model_Card.md:107-113](), [Stable_Diffusion_v1_Model_Card.md:99-106]()

## 5. Model Checkpoint Management

Stable Diffusion checkpoints contain the weights of all model components. The training pipeline saves checkpoints at regular intervals and when interrupted.

### 5.1 Checkpoint Structure

```mermaid
flowchart TD
    subgraph "Checkpoint Structure"
        Checkpoint["Model Checkpoint"] --> TextEncoder["CLIP Text\nEncoder Weights"]
        Checkpoint --> UNet["UNet\nWeights"]
        Checkpoint --> Autoencoder["Autoencoder\nWeights"]
        Checkpoint --> EMA["EMA\nWeights"]
        Checkpoint --> Optimizer["Optimizer\nState"]
    end
```

### 5.2 Checkpoint Configurations

The training pipeline offers several checkpoint-related configurations:

- **Regular checkpoints**: Saved at epoch intervals
- **Best checkpoints**: Saved based on monitored metrics
- **Step checkpoints**: Saved every N training steps
- **Last checkpoint**: Always saved for resuming training

Sources: [main.py:567-588](), [main.py:635-649]()

## 6. Fine-tuning Workflow

To fine-tune Stable Diffusion on custom datasets, follow these steps:

### 6.1 Preparing a Custom Dataset

1. Create a dataset class that returns image-text pairs
2. Configure the dataset in a YAML configuration file
3. Ensure proper preprocessing (image resizing, text tokenization)

### 6.2 Fine-tuning Configuration

Create a configuration file that:
1. Loads the base Stable Diffusion checkpoint
2. Configures your custom dataset
3. Sets appropriate hyperparameters (lower learning rate for fine-tuning)

### 6.3 Executing Fine-tuning

Run the fine-tuning with:

```bash
python main.py --base configs/your-finetune-config.yaml -t --gpus 0,1 --scale_lr False
```

Key fine-tuning parameters:

| Parameter | Recommended Value |
|-----------|------------------|
| Base Learning Rate | 1e-5 to 1e-6 |
| Training Steps | 1,000 to 10,000 |
| Batch Size | 4-32 (depending on GPU memory) |
| Gradient Accumulation | 2-4 |
| Validation Frequency | Every 100-500 steps |

Sources: [main.py:673-694](), [main.py:716-724]()

## 7. Distributed Training

The Stable Diffusion training pipeline supports distributed training across multiple GPUs and nodes using PyTorch Lightning's distributed strategies.

```mermaid
flowchart TD
    subgraph "Distributed Training"
        ConfigSetup["Configuration\nSetup"] --> DDPStrategy["DDP Strategy\nSetup"]
        DDPStrategy --> ProcessGroup["Process Group\nInitialization"]
        ProcessGroup --> DataSharding["Dataset\nSharding"]
        DataSharding --> SyncGradients["Gradient\nSynchronization"]
        
        SyncGradients --> GlobalBatch["Global Batch\nUpdate"]
    end
```

By default, the training uses Distributed Data Parallel (DDP) for multi-GPU training, which can be configured through the PyTorch Lightning Trainer.

Sources: [main.py:521-530](), [main.py:675-679]()

## 8. Hardware Requirements

Training Stable Diffusion from scratch requires substantial computational resources:

| Training Type | Minimum Hardware | Recommended Hardware |
|---------------|-----------------|---------------------|
| Full Training | 8x A100 40GB GPUs | 32x A100 80GB GPUs |
| Fine-tuning | 2x RTX 3090 24GB | 4x A100 40GB GPUs |
| Concept Fine-tuning | 1x RTX 3090 24GB | 2x RTX 3090 24GB |

The original model training used 32 nodes, each with 8x A100 GPUs, running for approximately 150,000 hours of compute time.

Sources: [Stable_Diffusion_v1_Model_Card.md:124-132]()

---

# Page: Safety Features

# Safety Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/rick.jpeg](assets/rick.jpeg)
- [scripts/tests/test_watermark.py](scripts/tests/test_watermark.py)

</details>



This document provides a comprehensive overview of the safety mechanisms implemented in Stable Diffusion to reduce the potential for misuse and increase transparency about AI-generated content. The safety features focus on two main components: the Safety Checker Module and the Invisible Watermarking system. For information about model limitations and ethical considerations, see [License and Usage Restrictions](#7).

## Overview of Safety Features

Stable Diffusion incorporates two primary safety features that work as post-processing components in the generation pipeline:

1. **Safety Checker Module**: Analyzes generated images to filter out potentially explicit or harmful content
2. **Invisible Watermarking**: Embeds imperceptible markers into all generated images to identify them as AI-generated

These safety features are integrated into the reference sampling scripts and work as the final steps in the image generation pipeline.

```mermaid
flowchart TD
    subgraph "Stable Diffusion Pipeline with Safety Features"
        Input["Text Prompt / Image Input"] --> ModelProcessing["Stable Diffusion\nModel Processing"]
        ModelProcessing --> RawOutput["Raw Generated Image"]
        RawOutput --> SafetyChecker["Safety Checker Module"]
        SafetyChecker --> |"Passes check"| Watermarker["Invisible Watermarker"]
        SafetyChecker --> |"Fails check"| Blocked["Content Blocked"]
        Watermarker --> FinalOutput["Final Output Image"]
    end
```

Sources: [README.md:87-91]()

## Safety Checker Module

The Safety Checker Module is designed to reduce the probability of explicit or harmful content being generated and distributed by the model. It acts as a filter that examines the final output image before it's delivered to the user.

### Integration in the Pipeline

The Safety Checker is executed after the raw image is generated by the diffusion model but before the watermarking process. If content is flagged as potentially inappropriate, it can be blocked from being delivered to the user.

```mermaid
flowchart LR
    subgraph "Safety Checker Operation"
        Image["Generated Image"] --> SafetyChecker["Safety Checker Module"]
        SafetyChecker --> Analysis["Content Analysis"]
        Analysis --> Decision{"Is Content\nAppropriate?"}
        Decision -->|"Yes"| Pass["Pass to Watermarker"]
        Decision -->|"No"| Block["Block Content"]
    end
```

Sources: [README.md:87-88]()

### Implementation

The Safety Checker Module is implemented as a component in the reference sampling scripts, specifically in `txt2img.py` and `img2img.py`. The implementation aims to balance content safety with minimal interference in legitimate use cases.

When using the reference scripts, the Safety Checker is automatically included in the pipeline. The Safety Checker was added to the repository via a pull request (PR #36).

Sources: [README.md:87-88]()

## Invisible Watermarking

The invisible watermarking feature embeds imperceptible information into all generated images, allowing for later identification of AI-generated content. This promotes transparency as AI-generated images become increasingly realistic.

### Watermarking Process

The watermarking system uses the `invisible-watermark` library to embed data that is imperceptible to human viewers but can be detected through specialized algorithms.

```mermaid
flowchart TD
    subgraph "Watermarking System"
        Image["Filtered Image"] --> Watermarker["Invisible Watermarker"]
        Watermarker --> EncodingProcess["Encoding Process\n(DWT-DCT Based)"]
        EncodingProcess --> WatermarkedImage["Watermarked Image"]
    end
```

Sources: [README.md:90-91](), [scripts/tests/test_watermark.py:1-14]()

### Watermark Detection

The repository includes a test script for watermark detection, which demonstrates how to verify if an image was generated by Stable Diffusion:

```mermaid
flowchart LR
    subgraph "Watermark Detection Process"
        Image["Image File"] --> OpenCV["CV2 Image Loading"]
        OpenCV --> Decoder["WatermarkDecoder"]
        Decoder --> DWTDCTExtraction["DWT-DCT Extraction"]
        DWTDCTExtraction --> WatermarkData["Extracted Watermark"]
        WatermarkData --> Verification["Verification"]
    end
```

Sources: [scripts/tests/test_watermark.py:1-14]()

The watermark detection uses the `WatermarkDecoder` class from the `imwatermark` library with specific parameters:

1. The decoder is initialized with mode 'bytes' and a size of 136 bytes
2. The decode method uses the 'dwtDct' algorithm (a combination of Discrete Wavelet Transform and Discrete Cosine Transform)
3. The extracted watermark is then decoded as UTF-8 text

```python
# Example of watermark detection from test_watermark.py
bgr = cv2.imread(img_path)
decoder = WatermarkDecoder('bytes', 136)
watermark = decoder.decode(bgr, 'dwtDct')
dec = watermark.decode('utf-8')
```

Sources: [scripts/tests/test_watermark.py:6-14]()

## Integration with Reference Scripts

Both safety features are automatically integrated into the reference sampling scripts provided in the repository. When using `txt2img.py` or `img2img.py`, these safety mechanisms are applied by default.

```mermaid
classDiagram
    class Pipeline {
        +sample()
        +process_output()
    }
    class SafetyChecker {
        +check_image(image)
        +filter_content()
    }
    class Watermarker {
        +add_watermark(image)
        +encode_watermark()
    }
    
    Pipeline --> SafetyChecker: uses
    Pipeline --> Watermarker: uses
    SafetyChecker --> Watermarker: passes safe images
```

Sources: [README.md:86-91]()

## Using Safety Features

To ensure that both the Safety Checker and watermarking are applied, use the reference scripts provided in the repository:

1. For text-to-image generation:
```
python scripts/txt2img.py --prompt "your prompt here" --plms
```

2. For image-to-image modification:
```
python scripts/img2img.py --prompt "your prompt here" --init-img path/to/image.jpg --strength 0.8
```

These scripts automatically include both safety features in the processing pipeline.

Sources: [README.md:93-101](), [README.md:176-177]()

## Dependencies

To use the safety features, ensure you have installed all required dependencies:

```
pip install transformers==4.19.2 diffusers invisible-watermark
```

The `invisible-watermark` package is specifically required for the watermarking functionality.

Sources: [README.md:36]()

## Limitations

It's important to note that while these safety features help mitigate some risks, they are not perfect solutions:

1. The Safety Checker may not catch all problematic content
2. The Safety Checker may occasionally flag benign content 
3. Watermarks can potentially be removed by determined actors through image manipulation

The README explicitly notes that commercial deployment should include additional safety mechanisms beyond what's provided in the repository.

Sources: [README.md:48-53]()

---

# Page: License and Usage Restrictions

# License and Usage Restrictions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page documents the licensing terms and usage restrictions that apply to the Stable Diffusion model and its associated code. Understanding these restrictions is essential for both research and commercial applications of the model.

## Overview of License

Stable Diffusion is released under the **CreativeML Open RAIL-M** license (dated August 22, 2022). This license was developed to balance open science with responsible AI development, allowing for broad use while preventing specific harmful applications.

```mermaid
flowchart TD
    A["CreativeML Open RAIL-M License"]
    A --> B["Permissive Grant of Rights"]
    A --> C["Use-based Restrictions"]
    
    B --> D["Copyright License"]
    B --> E["Patent License"]
    
    C --> F["Prohibited Uses Listed in Attachment A"]
    
    D --> G["Reproduce, Display, and Distribute"]
    E --> H["Make, Use, Sell, and Import"]
    
    F --> I["Legal Violations"]
    F --> J["Harm to Minors"]
    F --> K["False Information"]
    F --> L["Personal Data Misuse"]
    F --> M["Harassment"]
    F --> N["Automated Decision Making"]
    F --> O["Discrimination"]
    F --> P["Exploitation of Vulnerabilities"]
    F --> Q["Medical Advice"]
    F --> R["Law Enforcement/Justice Administration"]
```

Sources: [LICENSE:1-83](), [README.md:52-54]()

## License Goals and Structure

The CreativeML Open RAIL-M license serves dual purposes:

1. **Open Development**: Provides permissive rights similar to open-source licenses for research and development
2. **Responsible Use**: Incorporates specific restrictions to prevent harmful applications

The license consists of four main sections:
- **Preamble**: Background and goals
- **Intellectual Property Rights**: Copyright and patent grants
- **Conditions of Usage, Distribution, and Redistribution**: Terms for sharing and modifying
- **Other Provisions**: Disclaimers, liability limitations, and additional terms

```mermaid
graph TD
    subgraph "License_Structure"
        A["CreativeML Open RAIL-M License"]
        A --> B["Section I: Preamble"]
        A --> C["Section II: IP Rights"]
        A --> D["Section III: Usage Conditions"]
        A --> E["Section IV: Other Provisions"]
        A --> F["Attachment A: Use Restrictions"]
    end
    
    subgraph "Code_Repository"
        G["Stable Diffusion Repository"]
        G --> I["Model Weights"]
        G --> J["Source Code"]
        G --> K["Scripts"]
    end
    
    H["LICENSE File"] --- A
    G --- H
```

Sources: [LICENSE:6-62](), [README.md:53-54]()

## Intellectual Property Rights

The license grants broad intellectual property rights, making it permissive in many ways:

1. **Copyright License**: Perpetual, worldwide, non-exclusive, royalty-free rights to reproduce, display, and distribute the model and complementary material
2. **Patent License**: Rights to make, use, sell, and import the model and complementary material

These rights are subject to the usage restrictions specified in the license.

Sources: [LICENSE:35-41]()

## Usage Restrictions

The license explicitly prohibits using the model or its derivatives for certain purposes. These restrictions are detailed in Attachment A of the license and include:

| Prohibited Use Category | Description |
|-------------------------|-------------|
| Legal violations | Any way that violates applicable laws or regulations |
| Harm to minors | Exploiting or harming minors |
| Disinformation | Generating false information to harm others |
| Privacy violations | Generating personal identifiable information to harm individuals |
| Harassment | Defaming, disparaging, or harassing others |
| Automated decision-making | Fully automated decisions that impact legal rights or create binding obligations |
| Discrimination (behavior-based) | Discriminating based on online/offline social behavior or personal characteristics |
| Vulnerability exploitation | Exploiting vulnerabilities of specific groups |
| Discrimination (protected categories) | Discriminating based on legally protected characteristics |
| Medical advice | Providing medical advice or medical results interpretation |
| Legal/justice systems | Administration of justice, law enforcement, immigration, or asylum processes |

Sources: [LICENSE:67-82]()

## Model Distribution and Derivatives

When distributing the model or its derivatives, you must:

1. Include the use-based restrictions in any legal agreement governing the use or distribution
2. Provide a copy of the license to recipients
3. Mark any modified files with notices of your changes
4. Retain all copyright, patent, trademark, and attribution notices

Even if derivatives of the model are released under different license terms, they must still include the same use-based restrictions.

```mermaid
flowchart LR
    A["Original Model"] --> B["Your Distribution"]
    A --> C["Your Derivative Model"]
    
    B --> D["Third Party Recipients"]
    C --> E["Modified Distribution"]
    
    D -.-> F["Must Comply with\nUse Restrictions"]
    E -.-> F
    
    G["License Terms"] --> B
    G --> C
    
    subgraph "Requirements"
        H["Include Use Restrictions"]
        I["Provide License Copy"]
        J["Mark Modified Files"]
        K["Retain Notices"]
    end
    
    B --- H
    B --- I
    B --- J
    B --- K
    
    C --- H
```

Sources: [LICENSE:43-50](), [README.md:52]()

## Commercial Use Considerations

While commercial use is permitted under the license, the README explicitly states:

> **We do not recommend using the provided weights for services or products without additional safety mechanisms and considerations**

This caution is due to known limitations and biases documented in the model card. The weights are described as "research artifacts and should be treated as such."

For commercial applications, consider implementing:
- Additional safety filters beyond the included Safety Checker Module
- Content moderation systems
- User guidelines and restrictions
- Monitoring and feedback mechanisms

Sources: [README.md:52]()

## Model Outputs

The license makes the following claims regarding outputs generated by the model:

1. The licensor claims no rights in the output you generate using the model
2. You are accountable for the output you generate and its subsequent uses
3. No use of the output can contravene any provision stated in the license

This means that while you generally own the outputs, you remain responsible for ensuring they don't violate the use restrictions.

Sources: [LICENSE:51-52]()

## Disclaimers and Liability

The license includes standard disclaimers:

1. **No Warranty**: The model and materials are provided "AS IS" without warranties of any kind
2. **Limitation of Liability**: Contributors are not liable for damages arising from the use of the model
3. **Your Responsibility**: You are solely responsible for determining the appropriateness of using or redistributing the model

Sources: [LICENSE:55-60]()

## Updates and Restrictions

The licensor reserves the right to:

1. Restrict usage of the model in violation of the license (remotely or otherwise)
2. Update the model through electronic means
3. Modify the output of the model based on updates

Users are expected to make reasonable efforts to use the latest version of the model.

Sources: [LICENSE:55-56]()

## Relationship to Stable Diffusion System

The license and usage restrictions apply to the entire Stable Diffusion system, particularly affecting how the model can be deployed and used in applications.

```mermaid
graph TD
    subgraph "Stable_Diffusion_System"
        A["Stable Diffusion Model"] --- B["UNet Backbone"]
        A --- C["CLIP Text Encoder"]
        A --- D["Autoencoder"]
        A --- E["Sampler"]
        A --- F["Safety Checker"]
        A --- G["Watermarker"]
    end
    
    subgraph "License_Requirements"
        H["CreativeML Open RAIL-M"]
        I["Use Restrictions"]
        J["Distribution Terms"]
        K["Update Requirements"]
    end
    
    H --- A
    I --- F
    I --- usage["User Scripts\n(txt2img.py/img2img.py)"]
    J --- deployment["Model Deployment"]
    K --- versioning["Model Versioning"]
```

Sources: [README.md:52-54](), [LICENSE:1-83]()

## Summary

The CreativeML Open RAIL-M license provides a framework for broad use of Stable Diffusion while prohibiting specific harmful applications. Key points to remember:

1. Commercial use is permitted but not recommended without additional safety measures
2. Specific use cases are prohibited (see Attachment A of the license)
3. You own the outputs but remain responsible for their compliance with the license
4. When distributing the model or derivatives, you must maintain the use restrictions
5. The license includes standard disclaimers of warranty and liability

Understanding and complying with these license terms and usage restrictions is essential for responsible use of the Stable Diffusion model.

Sources: [LICENSE:1-83](), [README.md:52-54]()