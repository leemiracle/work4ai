<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/generative-models · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This document provides an introduction to Stability AI's generative-models repository, explaining its purpose, architecture, and capabilities. The repository contains several state-of-the-art diffusion-based generative models developed by Stability AI, ranging from text-to-image generation to advanced video and 3D applications.

For detailed information about specific components, see [Core Architecture](#2), [Conditioning System](#2.2), or individual models such as [SDXL and SD-Turbo](#3.1), [SVD](#3.2), [SV3D](#3.3), and [SV4D](#3.4).

Sources: [README.md:1-116]()

## Repository Highlights

- **Multiple Model Types**: Text-to-image (SDXL, SD-Turbo), image-to-video (SVD), image-to-3D-video (SV3D), and video-to-4D with novel view synthesis (SV4D)
- **Modular Architecture**: A clean, config-driven approach that separates different components of the generation pipeline
- **Common Core**: All models built on the same underlying `DiffusionEngine` architecture

The repository includes both model implementations and scripts for inference, allowing users to generate images, videos, and 3D content using pre-trained models.

Sources: [README.md:1-116](), [sgm/__init__.py:1-4]()

## Core Architecture Overview

The generative models in this repository are built on a modular architecture focused on the `DiffusionEngine` class, which serves as the central component for all models.

### Model Architecture Diagram

```mermaid
graph TD
    subgraph "Core Engine"
        DiffusionEngine["DiffusionEngine
        (Central Component)"]
    end
    
    subgraph "Model Types"
        SDXL["SDXL & SD-Turbo
        (Text-to-Image)"]
        SVD["SVD
        (Image-to-Video)"]
        SV3D["SV3D
        (Image-to-3D-Video)"]
        SV4D["SV4D
        (Video-to-4D)"]
    end
    
    subgraph "Key Components"
        Denoiser["Denoiser
        (Noise Prediction)"]
        Network["UNet/VideoUNet
        (Neural Network)"]
        Conditioner["GeneralConditioner
        (Input Processing)"]
        FirstStage["AutoencodingEngine
        (Latent Encoding)"]
        Sampler["Sampler
        (Diffusion Process)"]
    end
    
    DiffusionEngine --> Denoiser
    DiffusionEngine --> Network
    DiffusionEngine --> Conditioner
    DiffusionEngine --> FirstStage
    DiffusionEngine --> Sampler
    
    SDXL --> DiffusionEngine
    SVD --> DiffusionEngine
    SV3D --> DiffusionEngine
    SV4D --> DiffusionEngine
```

Sources: [README.md:117-143](), [sgm/__init__.py:1-4](), [sgm/models/__init__.py:1-3]()

### Key Components

The repository follows a modular design philosophy with several distinct components:

1. **DiffusionEngine**: The central class that orchestrates the generation process
2. **Denoiser**: Handles the denoising process in diffusion models
3. **Network**: Typically a UNet variant that performs the actual denoising
4. **GeneralConditioner**: Processes various input types (text, images, etc.)
5. **AutoencodingEngine**: Handles compression and reconstruction of images/videos
6. **Sampler**: Implements various sampling algorithms for the diffusion process

This modular approach allows for flexibility in configuring and extending the models.

Sources: [README.md:117-143](), [sgm/modules/__init__.py:1-6]()

## Model Progression

The repository shows a progression in generative capabilities from 2D images to increasingly complex spatial-temporal generation.

### Model Capability Progression

```mermaid
graph LR
    subgraph "Dimensionality"
        direction TB
        L2D["2D: Images"]
        L3D["3D: Videos"]
        L4D["4D: Novel View Videos"]
    end
    
    subgraph "Models"
        direction TB
        SDXL["SDXL & SD-Turbo"]
        SVD["SVD"]
        SV3D["SV3D"]
        SV4D["SV4D"]
    end
    
    subgraph "Input Types"
        direction TB
        Text["Text Prompts"]
        Image["Single Image"]
        Video["Video Frames"]
    end
    
    Text --> SDXL
    Image --> SVD
    Image --> SV3D
    Video --> SV4D
    
    SDXL --> L2D
    SVD --> L3D
    SV3D --> L3D
    SV4D --> L4D
```

Sources: [README.md:7-52]()

### Attention Mechanisms

A key component enabling the advanced capabilities is the attention mechanism, with specialized variants for different models:

1. **Standard Attention**: Used in SDXL and SD-Turbo for image generation
2. **Video Attention**: Specialized for temporal coherence in SVD
3. **Spacetime Attention**: Advanced attention mechanism used in SV3D and SV4D for novel view synthesis

```mermaid
graph TD
    subgraph "Attention Mechanisms"
        BasicAttention["Basic Attention
        (Self & Cross Attention)"]
        VideoAttention["Video Attention
        (Temporal Coherence)"]
        SpacetimeAttention["Spacetime Attention
        (Spatial-Temporal Integration)"]
    end
    
    subgraph "Models"
        SDXL["SDXL & SD-Turbo"]
        SVD["SVD"]
        SV3D["SV3D"]
        SV4D["SV4D"]
    end
    
    BasicAttention --> SDXL
    VideoAttention --> SVD
    SpacetimeAttention --> SV3D
    SpacetimeAttention --> SV4D
    
    BasicAttention --> |"Extended For"| VideoAttention
    VideoAttention --> |"Extended For"| SpacetimeAttention
```

Sources: [sgm/modules/spacetime_attention.py:1-596]()

## Generation Process

The diffusion-based generation follows a structured process that is common across all models, with variations for different tasks.

### Diffusion Pipeline

```mermaid
flowchart TD
    subgraph "Input Processing"
        Input["User Input
        (text/image/video)"] --> Conditioning["GeneralConditioner
        (input processing)"]
    end
    
    subgraph "Latent Space"
        Conditioning --> FirstStage["AutoencodingEngine
        (encode to latent)"]
        FirstStage --> |"latent representation"| DiffusionProcess
    end
    
    subgraph "Diffusion Process"
        DiffusionProcess["Diffusion Engine"] --> RandomNoise["Add Random Noise"]
        RandomNoise --> Denoising["Iterative Denoising
        (UNet prediction)"]
        Denoising --> |"guided by condition"| Sampler["Sampler
        (e.g., DDIM, Euler)"]
    end
    
    subgraph "Output Generation"
        Sampler --> |"denoised latent"| Decoder["Decoder
        (latent to pixel space)"]
        Decoder --> Output["Generated Output"]
    end
```

Sources: [README.md:117-143](), [sgm/models/__init__.py:1-3]()

## Configuration System

The repository uses a config-driven approach for model definition and training.

### Configuration Flow

```mermaid
graph TD
    subgraph "Configuration System"
        YAMLConfig["YAML Configuration Files"]
        YAMLConfig --> ModelConfig["Model Configuration"]
        YAMLConfig --> SamplerConfig["Sampler Configuration"]
        YAMLConfig --> ConditionerConfig["Conditioner Configuration"]
    end
    
    subgraph "Component Creation"
        InstantiateFunc["instantiate_from_config()"]
        ModelConfig --> InstantiateFunc
        SamplerConfig --> InstantiateFunc
        ConditionerConfig --> InstantiateFunc
        InstantiateFunc --> Components["Model Components"]
    end
    
    subgraph "Runtime"
        Components --> DiffusionEngine["DiffusionEngine"]
        DiffusionEngine --> Generation["Generation Process"]
    end
```

Sources: [README.md:117-143](), [sgm/util.py]()

## Licensing Information

The repository contains code and models with different licensing terms:

| Component | License | Description |
|-----------|---------|-------------|
| Code | MIT License | Permissive open-source license for the codebase |
| SDXL 1.0 | CreativeML Open RAIL++-M | License for SDXL-base-1.0 and SDXL-refiner-1.0 |
| SDXL 0.9 | Research License | More restrictive license for research purposes |
| Other Models | Various | See specific model documentation for license details |

Sources: [LICENSE-CODE](), [model_licenses/LICENSE-SDXL1.0](), [model_licenses/LICENSE-SDXL0.9]()

## Available User Interfaces

The repository provides multiple interfaces for using the models:

```mermaid
graph TD
    subgraph "Demo Interfaces"
        Streamlit["Streamlit Demos
        (text2img, img2img)"]
        GradioSVD["Gradio App for SVD"]
        GradioSV4D["Gradio App for SV4D"]
        TurboDemo["Turbo Demo for SDXL-Turbo"]
    end
    
    subgraph "Python Scripts"
        SimpleVideoSample["simple_video_sample.py
        (SVD, SV3D)"]
        SimpleVideoSample4D["simple_video_sample_4d.py
        (SV4D)"]
        SamplingPy["sampling.py
        (SDXL, SD-Turbo)"]
    end
    
    subgraph "Core Models"
        SDXL_Models["SDXL & SD-Turbo"]
        SVD_Model["SVD"]
        SV3D_Model["SV3D"]
        SV4D_Model["SV4D"]
    end
    
    Streamlit --> SDXL_Models
    TurboDemo --> SDXL_Models
    GradioSVD --> SVD_Model
    GradioSV4D --> SV4D_Model
    
    SimpleVideoSample --> SVD_Model
    SimpleVideoSample --> SV3D_Model
    SimpleVideoSample4D --> SV4D_Model
    SamplingPy --> SDXL_Models
```

Sources: [README.md:38-52](), [README.md:60-66](), [README.md:71-81](), [README.md:7-15]()

## Summary

The Stability AI generative-models repository provides a unified framework for diffusion-based generative models, ranging from text-to-image generation to advanced video and 3D applications. The codebase follows a modular, config-driven approach centered around the `DiffusionEngine` class, which handles the diffusion process for all model types. The repository includes several state-of-the-art pre-trained models (SDXL, SD-Turbo, SVD, SV3D, SV4D) along with scripts and interfaces for both inference and training.

Sources: [README.md:1-143](), [sgm/__init__.py:1-4]()

---

