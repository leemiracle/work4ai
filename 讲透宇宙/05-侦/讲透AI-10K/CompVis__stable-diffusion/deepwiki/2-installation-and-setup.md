<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 2 Installation and Setup · fetched 2026-11-19 -->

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

