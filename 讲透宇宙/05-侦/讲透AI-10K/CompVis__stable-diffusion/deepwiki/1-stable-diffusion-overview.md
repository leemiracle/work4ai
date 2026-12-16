<!-- source: DeepWiki mcp.deepwiki.com · repo CompVis/stable-diffusion · page 1 Stable Diffusion Overview · fetched 2026-11-19 -->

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

