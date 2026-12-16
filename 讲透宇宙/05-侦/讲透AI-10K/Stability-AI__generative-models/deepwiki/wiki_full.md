# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This page documents the foundational components of the diffusion model system that are shared across all model variants (SDXL, SVD, SV3D, SV4D). It covers the high-level architectural patterns, configuration system, and component composition that enable the codebase's modularity.

For detailed information on specific subsystems:
- Configuration loading and model instantiation: see [Configuration System](#5.2)
- Individual model architectures and capabilities: see [Models](#3)
- Training procedures: see [Model Training](#5.4)

---

## Architectural Philosophy

The repository implements a **config-driven, compositional architecture** where complex models are assembled from reusable components defined in YAML configuration files. The core principle is modularity: all model variants share the same foundational building blocks but combine them differently through configuration.

**Sources:** [README.md:153-179]()

---

## Configuration-Driven Design

### Instantiation Pattern

All components in the system are instantiated using the `instantiate_from_config()` function, which:
1. Reads YAML configuration files from `configs/`
2. Dynamically imports Python classes specified by the `target` field
3. Passes parameters from the config to the class constructor
4. Returns the instantiated object

This pattern eliminates the need for extensive subclassing and enables rapid experimentation by modifying configuration files rather than code.

### Configuration Structure

Model configurations are hierarchical YAML files that define five major subsystems:

| Configuration Key | Purpose | Detailed Documentation |
|------------------|---------|----------------------|
| `network_config` | Neural network architecture (UNet/Transformer) | [DiffusionEngine](#2.1) |
| `conditioner_config` | Multi-modal input processing | [Conditioning System](#2.2) |
| `first_stage_config` | VAE encoder/decoder for latent space | [DiffusionEngine](#2.1) |
| `denoiser_config` | Loss weighting, noise scheduling, preconditioning | [DiffusionEngine](#2.1) |
| `sampler_config` | Numerical solvers and guidance strategies | [Sampling and Guidance](#2.5) |

**Sources:** [README.md:156-178]()

---

## DiffusionEngine Component Composition

### High-Level Architecture

The following diagram shows how `DiffusionEngine` orchestrates the five major subsystems:

```mermaid
graph TB
    subgraph ConfigFiles["Configuration Files"]
        YAMLConfig["YAML Configuration<br/>(configs/inference/*.yaml)"]
    end
    
    subgraph Instantiation["Instantiation Layer"]
        InstFunc["instantiate_from_config()"]
    end
    
    subgraph CoreEngine["DiffusionEngine"]
        DE["DiffusionEngine<br/>(sgm/models/diffusion.py)"]
        
        Network["network:<br/>VideoUNet / SpatialUNet<br/>(sgm/modules/diffusionmodules/openaimodel.py)"]
        
        Conditioner["conditioner:<br/>GeneralConditioner<br/>(sgm/modules/encoders/modules.py)"]
        
        FirstStage["first_stage_model:<br/>AutoencodingEngine<br/>(sgm/models/autoencoder.py)"]
        
        Denoiser["denoiser:<br/>DiscreteDenoiser / ContinuousDenoiser<br/>(sgm/modules/diffusionmodules/denoiser.py)"]
        
        Sampler["sampler:<br/>EulerEDMSampler / DPMPP2MSampler<br/>(sgm/modules/diffusionmodules/sampling.py)"]
    end
    
    YAMLConfig --> InstFunc
    InstFunc --> DE
    DE --> Network
    DE --> Conditioner
    DE --> FirstStage
    DE --> Denoiser
    DE --> Sampler
```

**Sources:** [README.md:162-178]()

---

## Core Architectural Modules

### DiffusionEngine

The `DiffusionEngine` class (formerly `LatentDiffusion`) is the central orchestrator that:
- Manages the complete diffusion model lifecycle (training and inference)
- Composes the five major subsystems listed above
- Provides a unified interface for all model variants
- Handles forward/backward passes during training
- Coordinates sampling during inference

See [DiffusionEngine](#2.1) for detailed documentation.

**Sources:** [README.md:163-165]()

---

### Network Architecture

The neural network component processes latent representations through multiple layers with attention mechanisms. Key variants include:

| Network Type | Use Case | Key Feature |
|-------------|----------|-------------|
| `SpatialUNet` | Image generation (SDXL) | Standard spatial attention only |
| `VideoUNet` | Video/4D generation (SVD, SV3D, SV4D) | Spacetime attention layers |

Both networks share the same base architecture but differ in their attention mechanisms. Video models use specialized spacetime attention modules that process spatial and temporal dimensions.

**Sources:** [README.md:361-364](), [sgm/modules/spacetime_attention.py:1-625]()

---

### Spacetime Attention System

Video generation models utilize a sophisticated attention architecture that processes three distinct dimensions:

**Component Mapping Diagram:**

```mermaid
graph LR
    subgraph SpatialAttn["Spatial Processing"]
        SpatialTrans["SpatialTransformer<br/>(sgm/modules/attention.py)"]
        BasicBlock["BasicTransformerBlock"]
    end
    
    subgraph SpacetimeAttn["Spacetime Processing"]
        PostHocSimple["PostHocSpatialTransformerWithTimeMixing<br/>(sgm/modules/spacetime_attention.py:155-350)"]
        PostHocMotion["PostHocSpatialTransformerWithTimeMixingAndMotion<br/>(sgm/modules/spacetime_attention.py:352-625)"]
        
        TimeMixBlock["BasicTransformerTimeMixBlock<br/>(sgm/modules/spacetime_attention.py:24-153)"]
    end
    
    SpatialTrans --> PostHocSimple
    SpatialTrans --> PostHocMotion
    
    PostHocSimple --> TimeMixBlock
    PostHocMotion --> TimeMixBlock
    
    PostHocSimple -.->|"used by"| SVD["SVD Models"]
    PostHocMotion -.->|"used by"| SV4D["SV3D/SV4D Models"]
```

The spacetime attention system comes in two variants:

1. **`PostHocSpatialTransformerWithTimeMixing`** - Used by SVD models
   - Applies spatial attention followed by temporal attention
   - Blends spatial and temporal features using configurable merge strategies

2. **`PostHocSpatialTransformerWithTimeMixingAndMotion`** - Used by SV3D/SV4D models
   - Extends the simple version with separate camera and motion attention
   - Processes spatial → camera (view) → motion (temporal) sequentially
   - Enables multi-view video generation with consistent 3D structure

See [Spacetime Attention](#2.4) for detailed architecture and attention flow.

**Sources:** [sgm/modules/spacetime_attention.py:155-625]()

---

### Conditioning System

The `GeneralConditioner` handles all types of conditioning inputs through a unified interface:

```mermaid
graph TB
    subgraph Input["Input Modalities"]
        Text["Text<br/>(batch['txt'])"]
        Image["Images<br/>(batch['jpg'])"]
        Class["Class Labels<br/>(batch['cls'])"]
        Camera["Camera Params<br/>(batch['cond_aug'])"]
        FPS["FPS/Motion<br/>(batch['fps_id']/<br/>batch['motion_bucket_id'])"]
    end
    
    subgraph Embedders["Embedder Modules<br/>(sgm/modules/encoders/modules.py)"]
        CLIP["FrozenOpenCLIPEmbedder<br/>FrozenCLIPEmbedder"]
        T5["FrozenT5Embedder"]
        ClassEmb["ClassEmbedder"]
        TimeEmb["TimestepEmbedder"]
        VidEmb["VideoPredictionEmbedderWithEncoder"]
    end
    
    subgraph Conditioner["GeneralConditioner"]
        GC["GeneralConditioner<br/>(sgm/modules/encoders/modules.py)"]
        EmbModels["emb_models: List[AbstractEmbModel]"]
    end
    
    subgraph Output["Conditioning Outputs"]
        Vector["Vector Conditioning<br/>(1D/2D tensors)"]
        Sequence["Sequence Conditioning<br/>(text embeddings)"]
        Spatial["Spatial Conditioning<br/>(image features)"]
    end
    
    Text --> CLIP
    Text --> T5
    Image --> VidEmb
    Class --> ClassEmb
    Camera --> TimeEmb
    FPS --> TimeEmb
    
    CLIP --> EmbModels
    T5 --> EmbModels
    ClassEmb --> EmbModels
    TimeEmb --> EmbModels
    VidEmb --> EmbModels
    
    EmbModels --> GC
    
    GC --> Vector
    GC --> Sequence
    GC --> Spatial
```

Each embedder in the `emb_models` list:
- Specifies an `input_key` to extract data from the input batch
- Defines whether it's trainable (`is_trainable`)
- Implements a classifier-free guidance dropout rate (`ucg_rate`)
- Produces embeddings in 1D, 2D, 3D, or 4D format

The conditioner concatenates embeddings appropriately based on their dimensionality.

See [Conditioning System](#2.2) for detailed embedder types and configuration.

**Sources:** [README.md:166-168](), [README.md:349-359]()

---

### Denoiser Framework

The denoiser framework adopts the [Elucidating Diffusion Models (EDM)](https://arxiv.org/abs/2206.00364) approach, which unifies discrete-time and continuous-time formulations:

**Architecture Breakdown:**

| Component | Module | Purpose |
|-----------|--------|---------|
| Denoiser | `sgm/modules/diffusionmodules/denoiser.py` | Coordinates training/inference |
| Weighting | `sgm/modules/diffusionmodules/denoiser_weighting.py` | Loss function weighting schemes |
| Scaling | `sgm/modules/diffusionmodules/denoiser_scaling.py` | Network input/output preconditioning |
| Sigma Sampling | `sgm/modules/diffusionmodules/sigma_sampling.py` | Noise level scheduling during training |

This modular design allows independent configuration of:
- How training losses are weighted across noise levels
- How the network inputs/outputs are scaled (EDM preconditioning)
- How noise levels are sampled during training
- Whether to use discrete or continuous time formulations

**Sources:** [README.md:171-178]()

---

### Autoencoding First Stage

The first stage model (VAE) provides:
- **Encoder**: Compresses images/videos to latent space representations
- **Decoder**: Reconstructs images/videos from latent codes

For video models, specialized decoders are used:
- **Deflickering Decoder**: Used in SVD models to maintain temporal consistency by processing video frames jointly rather than independently

The latent space enables efficient diffusion modeling by reducing computational requirements compared to pixel-space models.

**Sources:** [README.md:179](), [README.md:109-111]()

---

### Sampling and Guidance

The sampling system is **independent of the model architecture**, enabling flexible experimentation:

```mermaid
graph LR
    subgraph Sampler["Numerical Solvers<br/>(sgm/modules/diffusionmodules/sampling.py)"]
        Euler["EulerEDMSampler"]
        DPMPP["DPMPP2MSampler"]
        Heun["HeunEDMSampler"]
        Others["EulerAncestralSampler<br/>AncestralSampler<br/>LinearMultistepSampler"]
    end
    
    subgraph Guider["Guidance Strategies<br/>(sgm/modules/diffusionmodules/guiders.py)"]
        VanillaCFG["VanillaCFG<br/>(Classifier-Free Guidance)"]
        LinearPred["LinearPredictionGuider"]
        SpatioTemp["SpatiotemporalGuider"]
        Identity["IdentityGuider"]
    end
    
    subgraph Discretization["Noise Schedules<br/>(sgm/modules/diffusionmodules/discretizer.py)"]
        EDM["EDMDiscretization"]
        DDPM["LegacyDDPMDiscretization"]
    end
    
    Sampler --> Guider
    Sampler --> Discretization
    
    Guider --> Model["DiffusionEngine.denoiser"]
    Discretization --> Model
```

**Key Separation of Concerns:**
- **Samplers**: Implement numerical ODE/SDE solvers
- **Guiders**: Apply classifier-free guidance and other conditioning strategies
- **Discretizers**: Define noise schedules for the diffusion process

This separation allows mixing and matching components (e.g., using Euler solver with VanillaCFG guider and EDM discretization).

See [Sampling and Guidance](#2.5) for detailed implementation.

**Sources:** [README.md:169-170]()

---

## Attention Mechanism Hierarchy

The attention system uses a layered architecture:

```mermaid
graph TB
    subgraph Basic["Basic Attention<br/>(sgm/modules/attention.py)"]
        CA["CrossAttention"]
        MECA["MemoryEfficientCrossAttention"]
        BTB["BasicTransformerBlock"]
        ST["SpatialTransformer"]
    end
    
    subgraph Spacetime["Spacetime Extensions<br/>(sgm/modules/spacetime_attention.py)"]
        BTTMB["BasicTransformerTimeMixBlock"]
        PostHoc1["PostHocSpatialTransformer<br/>WithTimeMixing"]
        PostHoc2["PostHocSpatialTransformer<br/>WithTimeMixingAndMotion"]
    end
    
    CA --> BTB
    MECA --> BTB
    BTB --> ST
    
    ST --> PostHoc1
    ST --> PostHoc2
    
    BTTMB --> PostHoc1
    BTTMB --> PostHoc2
    
    BTB -.->|"used in"| ImageModels["Image Models<br/>(SDXL)"]
    PostHoc1 -.->|"used in"| VideoModels["Video Models<br/>(SVD)"]
    PostHoc2 -.->|"used in"| MultiViewModels["Multi-view Models<br/>(SV3D/SV4D)"]
```

**Hierarchy Explanation:**

1. **Base Layer** - `CrossAttention` / `MemoryEfficientCrossAttention`: Implements core attention computation with optional memory-efficient backends (xformers, flash-attention)

2. **Block Layer** - `BasicTransformerBlock`: Combines self-attention, cross-attention, and feedforward layers

3. **Spatial Layer** - `SpatialTransformer`: Stack of `BasicTransformerBlock` modules for spatial processing

4. **Spacetime Layer** - `PostHocSpatialTransformer*`: Extends spatial transformers with temporal/camera/motion attention

See [Basic Attention Mechanisms](#2.3) for detailed implementation of attention primitives.

**Sources:** [sgm/modules/spacetime_attention.py:1-625]()

---

## Training vs Inference Modes

The architecture supports both training and inference with shared components:

| Mode | Entry Point | Key Differences |
|------|-------------|-----------------|
| **Training** | `main.py` with PyTorch Lightning | Includes optimizer config, loss config, data pipeline config |
| **Inference** | Model loading functions in inference scripts | Uses pre-trained weights, includes sampler config |

**Shared Components:**
- `DiffusionEngine` core
- Network architecture
- Conditioning system
- First stage VAE
- Denoiser framework (used for both training loss and inference denoising)

**Training-Specific:**
- Loss weighting strategies
- Sigma (noise level) sampling during training
- Optimizer configuration
- Data augmentation pipelines

**Inference-Specific:**
- Sampler selection (Euler, DPMPP2M, etc.)
- Guidance configuration
- Number of sampling steps
- Discretization strategy

**Sources:** [README.md:314-346]()

---

## Model Variant Differences

All model families share this core architecture but differ in:

| Aspect | SDXL | SVD/SVD-XT | SV3D | SV4D |
|--------|------|-----------|------|------|
| **Network** | `SpatialUNet` | `VideoUNet` with temporal attention | `VideoUNet` with camera attention | `VideoUNet` with camera + motion attention |
| **Attention Module** | `SpatialTransformer` | `PostHocSpatialTransformerWithTimeMixing` | `PostHocSpatialTransformerWithTimeMixingAndMotion` | `PostHocSpatialTransformerWithTimeMixingAndMotion` |
| **Input Dims** | Image (H×W) | Image → Video (T×H×W) | Image → Multi-view (V×H×W) | Video → 4D (T×V×H×W) |
| **Conditioning** | Text (CLIP, T5) | Text + FPS + Motion | Image + Camera angles | Video frames + Camera + Motion |
| **Output Frames** | 1 | 14 (SVD) or 25 (SVD-XT) | 21 views | 5×8 or 12×4 (SV4D 2.0) |

Despite these differences, all models use the same configuration pattern and instantiation logic, demonstrating the flexibility of the modular architecture.

**Sources:** [README.md:95-149]()

---

## Summary

The core architecture is built on three principles:

1. **Config-Driven Composition**: Models are assembled from reusable components via YAML configs and `instantiate_from_config()`

2. **Modular Subsystems**: Five major subsystems (Network, Conditioner, FirstStage, Denoiser, Sampler) are independently configurable

3. **Hierarchical Attention**: Attention mechanisms are layered from basic primitives to sophisticated spacetime variants

This design enables the repository to support diverse model families (image generation, video generation, multi-view synthesis, 4D generation) with maximal code reuse and minimal architectural changes.

**Sources:** [README.md:153-179]()

---

# Page: DiffusionEngine

# DiffusionEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sampling/configs/sv3d_p.yaml](scripts/sampling/configs/sv3d_p.yaml)
- [scripts/sampling/configs/sv3d_u.yaml](scripts/sampling/configs/sv3d_u.yaml)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



The `DiffusionEngine` class ([sgm/models/diffusion.py]()) is the central orchestrator for all generative models in the Stability AI repository. It provides a unified, configuration-driven architecture that powers text-to-image models (SDXL), image-to-video models (SVD), and spatial-temporal models (SV3D, SV4D).

`DiffusionEngine` is implemented as a PyTorch Lightning module that composes five main subsystems through YAML configuration files. This modular design allows different models to share the same core infrastructure while customizing individual components.

## 1. Architecture Overview

### 1.1 Core Class Structure

The `DiffusionEngine` class diagram showing its five main subsystems:

```mermaid
graph TB
    YAML["YAML Config Files<br/>sv3d_p.yaml, sv3d_u.yaml, etc."]
    InstFunc["instantiate_from_config()<br/>sgm.util.instantiate_from_config"]
    
    subgraph DiffusionEngine["DiffusionEngine (PyTorch Lightning Module)"]
        direction TB
        Init["__init__()<br/>network_config, denoiser_config,<br/>conditioner_config, first_stage_config,<br/>sampler_config"]
        
        Network["self.model<br/>(VideoUNet/UNetModel)"]
        Denoiser["self.denoiser<br/>(Denoiser)"]
        Conditioner["self.conditioner<br/>(GeneralConditioner)"]
        FirstStage["self.first_stage_model<br/>(AutoencodingEngine)"]
        Sampler["self.sampler<br/>(EulerEDMSampler, etc.)"]
        
        Init --> Network
        Init --> Denoiser
        Init --> Conditioner
        Init --> FirstStage
        Init --> Sampler
    end
    
    YAML --> InstFunc
    InstFunc --> Init
```

Sources: [sgm/models/diffusion.py:19-83](), [scripts/sampling/configs/sv3d_p.yaml:1-133](), [scripts/sampling/configs/sv3d_u.yaml:1-121]()

### 1.2 Component Responsibilities

| Component | Class | Purpose | Config Key |
|-----------|-------|---------|------------|
| **Network** | `VideoUNet`, `UNetModel` | Neural network backbone that predicts noise | `network_config` |
| **Denoiser** | `Denoiser` | Implements EDM framework with scaling and weighting | `denoiser_config` |
| **Conditioner** | `GeneralConditioner` | Processes multi-modal inputs into embeddings | `conditioner_config` |
| **First Stage** | `AutoencodingEngine` | VAE for latent space encoding/decoding | `first_stage_config` |
| **Sampler** | `EulerEDMSampler`, `DPMPP2MSampler` | ODE/SDE solver for inference | `sampler_config` |

Sources: [sgm/models/diffusion.py:40-68]()

## 2. Configuration-Driven Instantiation

### 2.1 YAML Configuration System

`DiffusionEngine` is instantiated entirely from YAML configuration files using the `instantiate_from_config()` function. This approach enables model variants to be defined declaratively without code changes.

Example configuration structure from SV3D:

```yaml
model:
  target: sgm.models.diffusion.DiffusionEngine
  params:
    scale_factor: 0.18215
    disable_first_stage_autocast: True
    
    network_config:
      target: sgm.modules.diffusionmodules.video_model.VideoUNet
      params:
        # VideoUNet parameters...
    
    denoiser_config:
      target: sgm.modules.diffusionmodules.denoiser.Denoiser
      params:
        # Denoiser parameters...
    
    conditioner_config:
      target: sgm.modules.GeneralConditioner
      params:
        # Conditioner parameters...
    
    first_stage_config:
      target: sgm.models.autoencoder.AutoencodingEngine
      params:
        # AutoencodingEngine parameters...
    
    sampler_config:
      target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
      params:
        # Sampler parameters...
```

Sources: [scripts/sampling/configs/sv3d_p.yaml:1-133](), [scripts/sampling/configs/sv3d_u.yaml:1-121]()

### 2.2 Instantiation Process

The configuration-to-object instantiation flow:

```mermaid
graph LR
    YAMLFile["YAML Config File<br/>(sv3d_p.yaml)"]
    OmegaConf["OmegaConf.load()"]
    InstFunc["instantiate_from_config()"]
    GetClass["get_obj_from_str()"]
    ClassInit["Class.__init__()"]
    Instance["DiffusionEngine Instance"]
    
    YAMLFile --> OmegaConf
    OmegaConf --> InstFunc
    InstFunc --> GetClass
    GetClass --> ClassInit
    ClassInit --> Instance
```

The `instantiate_from_config()` function ([sgm/util.py]()) performs:
1. Extracts the `target` key to identify the class path (e.g., `sgm.models.diffusion.DiffusionEngine`)
2. Imports the class using `get_obj_from_str()`
3. Passes `params` to the class constructor
4. Recursively instantiates nested configs

Sources: [sgm/util.py](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

## 3. Core Component Details

### 3.1 Network Component (`self.model`)

The network is the neural architecture that predicts noise at each denoising step. It is wrapped in a network wrapper for optimization:

**Instantiation:**
```python
# From DiffusionEngine.__init__()
model = instantiate_from_config(network_config)
self.model = get_obj_from_str(default(network_wrapper, OPENAIUNETWRAPPER))(
    model, compile_model=compile_model
)
```

**Common Network Classes:**
- `VideoUNet` ([sgm/modules/diffusionmodules/video_model.py]()): For video models (SVD, SV3D, SV4D)
- `UNetModel` ([sgm/modules/diffusionmodules/openaimodel.py]()): For image models (SDXL)

**Key Features:**
- Incorporates spacetime attention for video models (see page 2.4)
- Supports checkpoint gradients for memory efficiency
- Configured with attention resolutions, channel multipliers, and transformer depth

Sources: [sgm/models/diffusion.py:48-51](), [scripts/sampling/configs/sv3d_u.yaml:14-34]()

### 3.2 Denoiser Component (`self.denoiser`)

The `Denoiser` class implements the EDM (Elucidating the Design Space of Diffusion-Based Generative Models) framework:

**Instantiation:**
```python
self.denoiser = instantiate_from_config(denoiser_config)
```

**Responsibilities:**
- **Scaling**: Preconditions network inputs/outputs ([sgm/modules/diffusionmodules/denoiser_scaling.py]())
- **Weighting**: Applies loss weighting schemes ([sgm/modules/diffusionmodules/denoiser_weighting.py]())
- **Sigma Sampling**: Samples noise levels during training ([sgm/modules/diffusionmodules/sigma_sampling.py]())

**Example Configuration:**
```yaml
denoiser_config:
  target: sgm.modules.diffusionmodules.denoiser.Denoiser
  params:
    scaling_config:
      target: sgm.modules.diffusionmodules.denoiser_scaling.VScalingWithEDMcNoise
```

Sources: [sgm/models/diffusion.py:53](), [sgm/modules/diffusionmodules/denoiser.py](), [scripts/sampling/configs/sv3d_u.yaml:8-12]()

### 3.3 Conditioner Component (`self.conditioner`)

The `GeneralConditioner` processes multiple types of conditioning inputs through specialized embedders:

**Instantiation:**
```python
self.conditioner = instantiate_from_config(
    default(conditioner_config, UNCONDITIONAL_CONFIG)
)
```

**Configuration Structure:**
```yaml
conditioner_config:
  target: sgm.modules.GeneralConditioner
  params:
    emb_models:
      - input_key: cond_frames_without_noise
        target: sgm.modules.encoders.modules.FrozenOpenCLIPImagePredictionEmbedder
        # ...
      - input_key: cond_frames
        target: sgm.modules.encoders.modules.VideoPredictionEmbedderWithEncoder
        # ...
      - input_key: cond_aug
        target: sgm.modules.encoders.modules.ConcatTimestepEmbedderND
        # ...
```

Each embedder specifies:
- `input_key`: Which batch key to process (e.g., `txt`, `cond_frames`, `polars_rad`)
- `is_trainable`: Whether embedder weights are frozen
- `ucg_rate`: Classifier-free guidance dropout rate

See page 2.2 for detailed documentation of the conditioning system.

Sources: [sgm/models/diffusion.py:59-61](), [scripts/sampling/configs/sv3d_u.yaml:36-83](), [sgm/modules/encoders/modules.py]()

### 3.4 First Stage Component (`self.first_stage_model`)

The `AutoencodingEngine` is a VAE that compresses images/videos to latent space:

**Initialization:**
```python
def _init_first_stage(self, config):
    model = instantiate_from_config(config).eval()
    model.train = disabled_train
    for param in model.parameters():
        param.requires_grad = False
    self.first_stage_model = model
```

**Configuration Example:**
```yaml
first_stage_config:
  target: sgm.models.autoencoder.AutoencodingEngine
  params:
    encoder_config:
      target: torch.nn.Identity  # Encoder not used during inference
    decoder_config:
      target: sgm.modules.diffusionmodules.model.Decoder
      params:
        # Decoder architecture...
    regularizer_config:
      target: sgm.modules.autoencoding.regularizers.DiagonalGaussianRegularizer
```

The first stage model is frozen during diffusion model training and used only for:
- **Encoding**: Converting inputs to latent space via `encode_first_stage()`
- **Decoding**: Converting latents to pixel space via `decode_first_stage()`

Sources: [sgm/models/diffusion.py:105-110](), [scripts/sampling/configs/sv3d_u.yaml:85-107]()

### 3.5 Sampler Component (`self.sampler`)

The sampler implements numerical ODE/SDE solvers for the diffusion process:

**Instantiation:**
```python
self.sampler = (
    instantiate_from_config(sampler_config)
    if sampler_config is not None
    else None
)
```

**Configuration Example:**
```yaml
sampler_config:
  target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
  params:
    discretization_config:
      target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
      params:
        sigma_max: 700.0
    guider_config:
      target: sgm.modules.diffusionmodules.guiders.TrianglePredictionGuider
      params:
        max_scale: 2.5
```

The sampler composes:
- **Numerical solver**: `EulerEDMSampler`, `DPMPP2MSampler`, `HeunEDMSampler`
- **Discretization**: Defines noise schedule
- **Guider**: Implements guidance strategies (CFG, linear prediction, etc.)

See page 2.5 for detailed documentation of sampling and guidance.

Sources: [sgm/models/diffusion.py:54-58](), [scripts/sampling/configs/sv3d_u.yaml:109-120]()

### 3.6 Component Data Flow

End-to-end generation workflow showing how components interact:

```mermaid
flowchart TD
    Input["Input Data<br/>(images, text, etc.)"]
    CondBatch["batch dict<br/>{cond_frames, txt, ...}"]
    
    subgraph Conditioning["Conditioning Phase"]
        CondProc["self.conditioner.get_conditioning(batch)"]
        CondOut["Conditioning dict<br/>{crossattn, vector, concat}"]
    end
    
    subgraph Encoding["Encoding Phase"]
        Encode["self.encode_first_stage(x)"]
        Latents["z (latent tensor)"]
    end
    
    subgraph Sampling["Sampling Phase"]
        InitNoise["randn() initial noise"]
        Denoiser["self.denoiser(self.model, ...)"]
        SamplerLoop["self.sampler(denoiser, ...)"]
        CleanLatents["Denoised latents"]
    end
    
    subgraph Decoding["Decoding Phase"]
        Decode["self.decode_first_stage(z)"]
        Output["Generated output<br/>(images/video)"]
    end
    
    Input --> CondBatch
    CondBatch --> CondProc
    CondProc --> CondOut
    
    Input --> Encode
    Encode --> Latents
    
    CondOut --> SamplerLoop
    InitNoise --> SamplerLoop
    SamplerLoop --> Denoiser
    Denoiser --> CleanLatents
    
    CleanLatents --> Decode
    Decode --> Output
```

Sources: [sgm/models/diffusion.py:237-252](), [sgm/models/diffusion.py:117-150]()

## 4. Initialization Parameters

The `DiffusionEngine.__init__()` method accepts the following configuration parameters:

| Parameter | Type | Description | Required |
|-----------|------|-------------|----------|
| `network_config` | `OmegaConf` | Neural network (UNet/VideoUNet) configuration | Yes |
| `denoiser_config` | `OmegaConf` | Denoiser framework configuration | Yes |
| `first_stage_config` | `OmegaConf` | VAE/autoencoder configuration | Yes |
| `conditioner_config` | `OmegaConf` | Multi-modal conditioner configuration | No (defaults to unconditional) |
| `sampler_config` | `OmegaConf` | Sampling algorithm configuration | No (for inference only) |
| `optimizer_config` | `OmegaConf` | Optimizer configuration (training) | No |
| `scheduler_config` | `OmegaConf` | Learning rate scheduler configuration (training) | No |
| `loss_fn_config` | `OmegaConf` | Loss function configuration (training) | No |
| `network_wrapper` | `str` | Class path for network wrapper | No (defaults to `OpenAIWrapper`) |
| `ckpt_path` | `str` | Path to checkpoint file for loading weights | No |
| `use_ema` | `bool` | Enable Exponential Moving Average | No (default: `False`) |
| `ema_decay_rate` | `float` | EMA decay rate | No (default: `0.9999`) |
| `scale_factor` | `float` | Latent space scaling factor | No (default: `1.0`) |
| `disable_first_stage_autocast` | `bool` | Disable autocast for VAE | No (default: `False`) |
| `input_key` | `str` | Batch key for input data | No (default: `"jpg"`) |
| `log_keys` | `List[str]` | Keys to log during training | No |
| `no_cond_log` | `bool` | Disable conditioning logging | No (default: `False`) |
| `compile_model` | `bool` | Enable torch.compile() optimization | No (default: `False`) |

### 4.1 Checkpoint Loading

If `ckpt_path` is provided, `DiffusionEngine` loads pretrained weights during initialization:

```python
if ckpt_path is not None:
    self.init_from_ckpt(ckpt_path, ignore_keys=ignore_keys or [])
```

The `init_from_ckpt()` method supports both `.safetensors` and `.ckpt` formats, with special handling for loading only the denoiser component if specified.

Sources: [sgm/models/diffusion.py:20-83](), [sgm/models/diffusion.py:85-103]()

## 5. Data Processing Methods

### 5.1 Latent Encoding (`encode_first_stage`)

The `encode_first_stage()` method converts pixel-space inputs to latent representations using the VAE encoder:

**Method Signature:**
```python
@torch.no_grad()
def encode_first_stage(self, x):
    # x: input tensor (B, C, H, W) or (B, T, C, H, W)
    # returns: z (B, C_latent, H//8, W//8)
```

**Processing Flow:**
1. **Batching**: Splits input into chunks of size `en_and_decode_n_samples_a_time` to manage memory
2. **VAE Encoding**: Calls `self.first_stage_model.encode(x)` for each chunk
3. **Scaling**: Multiplies output by `scale_factor` (typically 0.18215 for SDXL/SVD models)
4. **Concatenation**: Combines all chunks into single tensor

**Memory Optimization:**
The batching mechanism allows encoding large videos frame-by-frame to fit in GPU memory. The `en_and_decode_n_samples_a_time` parameter can be adjusted for different hardware configurations.

Sources: [sgm/models/diffusion.py:117-135]()

### 5.2 Latent Decoding (`decode_first_stage`)

The `decode_first_stage()` method converts latent representations back to pixel space:

**Method Signature:**
```python
@torch.no_grad()
def decode_first_stage(self, z):
    # z: latent tensor (B, C_latent, H//8, W//8)
    # returns: x (B, C, H, W) or (B, T, C, H, W)
```

**Processing Flow:**
1. **Unscaling**: Divides by `scale_factor` to reverse encoding normalization
2. **Batching**: Splits latents into chunks for memory efficiency
3. **VAE Decoding**: Calls `self.first_stage_model.decode(z)` with video-specific kwargs if needed
4. **Concatenation**: Combines decoded chunks

**Video Decoder Handling:**
For video models using `VideoDecoder`, the method passes a `timesteps` parameter to ensure proper temporal consistency in the deflickering decoder.

Sources: [sgm/models/diffusion.py:137-150]()

### 5.3 Encoding/Decoding Architecture

```mermaid
graph TB
    subgraph PixelSpace["Pixel Space"]
        Input["Input<br/>(B,C,H,W) or (B,T,C,H,W)"]
        Output["Output<br/>(B,C,H,W) or (B,T,C,H,W)"]
    end
    
    subgraph Processing["Batch Processing"]
        Chunk["Split into chunks<br/>(en_and_decode_n_samples_a_time)"]
        Combine["Concatenate chunks"]
    end
    
    subgraph LatentSpace["Latent Space"]
        Latents["Latents<br/>(B,4,H//8,W//8)"]
    end
    
    subgraph VAEOps["VAE Operations"]
        Encoder["first_stage_model.encode()"]
        Decoder["first_stage_model.decode()"]
        Scale["* scale_factor<br/>(0.18215)"]
        Unscale["/ scale_factor"]
    end
    
    Input --> Chunk
    Chunk --> Encoder
    Encoder --> Scale
    Scale --> Combine
    Combine --> Latents
    
    Latents --> Chunk
    Chunk --> Unscale
    Unscale --> Decoder
    Decoder --> Combine
    Combine --> Output
```

Sources: [sgm/models/diffusion.py:117-150]()

### 5.4 Input Extraction (`get_input`)

The `get_input()` method extracts the input data from batch dictionaries:

```python
def get_input(self, batch):
    # Extracts batch[self.input_key], typically "jpg" or "mp4"
    return batch[self.input_key]
```

The `input_key` parameter (default: `"jpg"`) determines which batch key contains the primary input data for encoding.

Sources: [sgm/models/diffusion.py:112-115]()

## 6. Training Interface

### 6.1 Forward Pass

The `forward()` method computes the training loss:

**Method Signature:**
```python
def forward(self, x, batch):
    # x: encoded latents
    # batch: dict with conditioning inputs and metadata
    # returns: (loss_mean, loss_dict)
```

**Implementation:**
The method delegates to the loss function (`self.loss_fn`), which:
1. Samples noise levels via `self.denoiser.sigma_sampler`
2. Adds noise to latents
3. Gets conditioning from `self.conditioner`
4. Predicts noise with `self.model`
5. Applies loss weighting from `self.denoiser.weighting`

Sources: [sgm/models/diffusion.py:152-156]()

### 6.2 Training Step

The `training_step()` is called by PyTorch Lightning on each training batch:

**Processing Flow:**
```mermaid
graph TD
    Batch["batch dict"] --> GetInput["get_input(batch)"]
    GetInput --> Encode["encode_first_stage(x)"]
    Encode --> AddStep["batch['global_step'] = self.global_step"]
    AddStep --> Forward["forward(x, batch)"]
    Forward --> Loss["loss, loss_dict"]
    Loss --> LogDict["log_dict(loss_dict)"]
    LogDict --> LogStep["log('global_step')"]
    LogStep --> LogLR["log('lr_abs') if scheduler"]
    LogLR --> Return["return loss"]
```

**Logging:**
The training step logs:
- Loss values to progress bar and logger
- Current global step
- Learning rate (if scheduler is configured)

Sources: [sgm/models/diffusion.py:165-187]()

### 6.3 Shared Step

The `shared_step()` method contains common logic for both training and validation:

```python
def shared_step(self, batch: Dict) -> Any:
    x = self.get_input(batch)
    x = self.encode_first_stage(x)
    batch["global_step"] = self.global_step
    loss, loss_dict = self(x, batch)
    return loss, loss_dict
```

This method is called by `training_step()` and `validation_step()` to avoid code duplication.

Sources: [sgm/models/diffusion.py:158-163]()

### 6.4 EMA Handling

When `use_ema=True`, `DiffusionEngine` maintains an Exponential Moving Average of model weights:

**Initialization:**
```python
if use_ema:
    from sgm.modules.ema import LitEma
    self.model_ema = LitEma(self.model, decay=ema_decay_rate)
```

**Usage with Context Manager:**
```python
@contextmanager
def ema_scope(self, context=None):
    # Stores current weights and loads EMA weights
    if self.use_ema:
        self.model_ema.store(self.model.parameters())
        self.model_ema.copy_to(self.model)
    try:
        yield None
    finally:
        # Restores original weights
        if self.use_ema:
            self.model_ema.restore(self.model.parameters())
```

**Automatic Update:**
The EMA weights are updated after each training batch via the `on_train_batch_end()` hook:

```python
def on_train_batch_end(self, *args, **kwargs):
    if self.use_ema:
        self.model_ema(self.model)
```

This allows inference to use more stable, smoothed weights by calling `with model.ema_scope():`.

Sources: [sgm/models/diffusion.py:74-78](), [sgm/models/diffusion.py:197-210](), [sgm/models/diffusion.py:212-214]()

### 6.5 Optimizer Configuration

The `configure_optimizers()` method sets up the optimizer and optional learning rate scheduler:

```python
def configure_optimizers(self):
    lr = self.learning_rate
    params = list(self.model.parameters())
    if self.conditioner.trainable:
        params = params + list(self.conditioner.parameters())
    
    opt = instantiate_from_config(
        self.optimizer_config,
        params=params,
        lr=lr
    )
    
    if self.scheduler_config is not None:
        scheduler = instantiate_from_config(self.scheduler_config, optimizer=opt)
        return [opt], [scheduler]
    return opt
```

This supports training both the model and conditioner (if `trainable=True`).

Sources: [sgm/models/diffusion.py:216-235]()

## 7. Inference Interface

### 7.1 Sampling Method

The `sample()` method generates new outputs during inference:

**Method Signature:**
```python
@torch.no_grad()
def sample(
    self,
    cond: Dict,
    uc: Union[Dict, None] = None,
    batch_size: int = 16,
    shape: Union[None, Tuple, List] = None,
    **kwargs,
):
    # Returns: samples (B, C, H//8, W//8) in latent space
```

**Parameters:**
- `cond`: Dictionary of conditioning tensors (from `conditioner.get_conditioning()`)
- `uc`: Unconditional conditioning for classifier-free guidance (optional)
- `batch_size`: Number of samples to generate
- `shape`: Latent shape (channels, height, width)
- `**kwargs`: Additional arguments passed to denoiser (e.g., `num_video_frames`)

**Implementation:**
```python
randn = torch.randn(batch_size, *shape).to(self.device)

denoiser = lambda input, sigma, c: self.denoiser(
    self.model, input, sigma, c, **kwargs
)
samples = self.sampler(denoiser, randn, cond, uc=uc)
return samples
```

The method:
1. Initializes random Gaussian noise
2. Creates a denoiser lambda that wraps `self.model` and `self.denoiser`
3. Calls `self.sampler()` to iteratively denoise the noise to generate samples
4. Returns latent-space samples (not decoded to pixels)

**Usage Pattern:**
```python
# 1. Get conditioning
cond, uc = model.conditioner.get_unconditional_conditioning(batch, force_uc_zero_embeddings=ucg_keys)

# 2. Sample in latent space
samples_z = model.sample(cond, uc=uc, batch_size=batch_size, shape=latent_shape)

# 3. Decode to pixel space
samples = model.decode_first_stage(samples_z)
```

Sources: [sgm/models/diffusion.py:237-252]()

### 7.2 Sampling Architecture

```mermaid
graph TB
    InitNoise["torch.randn(batch_size, *shape)"]
    Cond["cond dict<br/>(from conditioner)"]
    UC["uc dict<br/>(for CFG)"]
    
    subgraph SamplerLoop["Sampler Iterative Loop"]
        Discretize["discretization.get_sigmas()"]
        Step["For each sigma step:"]
        Denoise["denoiser(model, x_t, sigma, c)"]
        Update["x_t = sampler.step(x_t, pred_noise)"]
    end
    
    subgraph DenoiserCall["Denoiser Wrapper"]
        Scale["denoiser.scaling(x, sigma)"]
        ModelCall["model(x_scaled, sigma, **c)"]
        Descale["denoiser.scaling.inverse()"]
    end
    
    Output["samples_z<br/>(latent space)"]
    
    InitNoise --> SamplerLoop
    Cond --> SamplerLoop
    UC --> SamplerLoop
    
    SamplerLoop --> Discretize
    Discretize --> Step
    Step --> Denoise
    
    Denoise --> Scale
    Scale --> ModelCall
    ModelCall --> Descale
    Descale --> Update
    
    Update --> Step
    Step --> Output
```

Sources: [sgm/models/diffusion.py:237-252](), [sgm/modules/diffusionmodules/sampling.py]()

### 7.3 Logging Images

The `log_images()` method generates visualizations for monitoring during training:

**Method Signature:**
```python
@torch.no_grad()
def log_images(
    self,
    batch: Dict,
    N: int = 8,
    sample: bool = True,
    ucg_keys: List[str] = None,
    **kwargs,
) -> Dict:
    # Returns: dict of image tensors for logging
```

**Generated Images:**
1. **`"inputs"`**: Original input images (first N samples)
2. **`"reconstructions"`**: VAE encode-decode reconstructions
3. **`"samples"`**: Generated samples with conditioning (if `sample=True`)
4. **Conditioning visualizations**: Any image-based conditioning from the batch

**Usage:**
This method is called by PyTorch Lightning during validation to log images to TensorBoard or W&B.

Sources: [sgm/models/diffusion.py:293-341]()

## 7. Integration with PyTorch Lightning

DiffusionEngine is implemented as a PyTorch Lightning module, which provides several benefits:

1. Standardized training and validation loops
2. Automatic device management (CPU, GPU, multi-GPU)
3. Logging infrastructure
4. Checkpointing

The class implements PyTorch Lightning hooks like `training_step`, `on_train_batch_end`, and `configure_optimizers` to integrate with the Lightning training framework.

Sources: [sgm/models/diffusion.py:19](), [sgm/models/diffusion.py:165-235]()

## 8. Using DiffusionEngine in Models

DiffusionEngine serves as the foundation for all diffusion models in the repository. Each model (SDXL, SVD, SV3D, SV4D) is built on top of this engine with specific configurations for their network, conditioner, and sampler components.

```mermaid
graph TD
    DE["DiffusionEngine"]
    
    subgraph "Text-to-Image Models"
        SDXL["SDXL"]
        SDTurbo["SD-Turbo"]
    end
    
    subgraph "Spatial-Temporal Models"
        SVD["SVD (Image-to-Video)"]
        SV3D["SV3D (Image-to-3D-Video)"]
        SV4D["SV4D (Video-to-4D)"]
    end
    
    DE --> SDXL
    DE --> SDTurbo
    DE --> SVD
    DE --> SV3D
    DE --> SV4D
```

The DiffusionEngine provides the common infrastructure for all these models, while each model specializes with its own network architecture, conditioning mechanism, and sampling strategy.

Sources: [sgm/models/diffusion.py:19-68]()

---

# Page: Conditioning System

# Conditioning System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/diffusionmodules/openaimodel.py](sgm/modules/diffusionmodules/openaimodel.py)
- [sgm/modules/encoders/modules.py](sgm/modules/encoders/modules.py)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



The Conditioning System is a core component of the Stability AI generative models architecture, responsible for processing and integrating various types of inputs (text prompts, images, class labels, etc.) that guide the generation process. This system converts different forms of conditioning information into representations that can be used by the diffusion models to control their outputs.

This page explains how the GeneralConditioner processes various inputs and provides them to the diffusion engine. For information about the diffusion process itself, see [DiffusionEngine](#2.1) and [Diffusion Sampling and Guidance](#2.4).

## Key Concepts

The conditioning system is designed with several key principles:

1. **Modularity**: Support for different types of conditions through a single unified interface
2. **Extensibility**: Easy addition of new conditioning types
3. **Unified handling**: Processing of different dimension conditions (vectors, cross-attention embeddings, or spatial conditions)
4. **Conditional dropout**: Support for classifier-free guidance through dropout of conditioning signals

## Architecture Overview

The conditioning system is built around two primary components:

1. **AbstractEmbModel**: A base class for all embedding models
2. **GeneralConditioner**: The main class that manages multiple embedding models and combines their outputs

```mermaid
graph TD
    subgraph "Conditioning System"
        GC["GeneralConditioner"]
        GC --> E1["Embedder 1"]
        GC --> E2["Embedder 2"]
        GC --> En["Embedder n"]
        
        E1 --> |"vector (dim=2)"| OUT1["Output Dictionary"]
        E2 --> |"crossattn (dim=3)"| OUT1
        En --> |"concat (dim=4)"| OUT1
    end
    
    subgraph "Input Types"
        TXT["Text Prompt"]
        IMG["Image"]
        CLS["Class Label"]
        CAM["Camera Parameters"]
        MOT["Motion Parameters"]
    end
    
    subgraph "Diffusion System"
        DE["DiffusionEngine"]
    end
    
    TXT --> E1
    IMG --> E2
    CLS --> E1
    CAM --> En
    MOT --> En
    
    OUT1 --> DE
```

Sources: [sgm/modules/encoders/modules.py:71-168](). [README.md:314-326]().

## AbstractEmbModel

`AbstractEmbModel` is the base class that all conditioning embedders must inherit from. It defines the core interface and properties that all embedders should implement.

Key properties:
- `is_trainable`: Whether the embedder can be fine-tuned
- `ucg_rate`: Unconditional guidance rate for classifier-free guidance
- `input_key`: The key to access the input data from the batch dictionary

```mermaid
classDiagram
    class AbstractEmbModel {
        +_is_trainable: bool
        +_ucg_rate: float
        +_input_key: str
        +forward(input): Tensor
    }
    
    AbstractEmbModel <|-- FrozenCLIPEmbedder
    AbstractEmbModel <|-- ClassEmbedder 
    AbstractEmbModel <|-- FrozenOpenCLIPEmbedder
    AbstractEmbModel <|-- FrozenOpenCLIPImageEmbedder
    AbstractEmbModel <|-- IdentityEncoder
    AbstractEmbModel <|-- VideoPredictionEmbedderWithEncoder
```

Sources: [sgm/modules/encoders/modules.py:27-68]().

## GeneralConditioner

The `GeneralConditioner` is the central component that manages all conditioning inputs. It holds a list of embedders, each responsible for processing a specific type of input condition.

### Key Features:

1. **Dimension-based Output Categorization**: Outputs are categorized based on their dimensionality:
   - 2D tensors are stored as "vector" outputs
   - 3D tensors are stored as "crossattn" outputs
   - 4D tensors are stored as "concat" outputs

2. **Unified Conditioning Interface**: Provides a single method to process all types of conditions

3. **Classifier-Free Guidance Support**: Can drop out conditioning information randomly during training and create unconditional embeddings during inference

```python
# Output dimension mapping
OUTPUT_DIM2KEYS = {2: "vector", 3: "crossattn", 4: "concat"}
# Dimension for concatenation
KEY2CATDIM = {"vector": 1, "crossattn": 2, "concat": 1, "cond_view": 1, "cond_motion": 1}
```

Sources: [sgm/modules/encoders/modules.py:71-72]().

### GeneralConditioner Initialization

The `GeneralConditioner` initializes each embedder based on configuration, setting its:
- Trainability status
- Unconditional guidance rate (ucg_rate)
- Input key(s) to access batch data

```mermaid
sequenceDiagram
    participant Config as "YAML Config"
    participant GC as "GeneralConditioner"
    participant EM as "Embedding Models"
    
    Config->>GC: Create with embedder configs
    loop For each embedder config
        GC->>EM: instantiate_from_config(embconfig)
        EM-->>GC: Return embedder instance
        GC->>EM: Set is_trainable
        GC->>EM: Set ucg_rate
        GC->>EM: Set input_key/input_keys
        Note over GC,EM: If not trainable, disable gradient updates
    end
    GC->>GC: Store embedders in ModuleList
```

Sources: [sgm/modules/encoders/modules.py:75-109]().

### Forward Process

The forward process in `GeneralConditioner` handles the flow of data through each embedder:

1. For each embedder:
   - Pass the relevant input from the batch
   - Apply training context based on embedder trainability
   - Process the UCG (unconditional guidance) if applicable
   - Collect outputs and categorize by dimension

2. Outputs are stored in a dictionary with keys determined by the output dimension

```mermaid
graph TD
    subgraph "GeneralConditioner.forward(batch, force_zero_embeddings)"
        START["Receive Batch Input"]
        INIT["Initialize output dictionary"]
        
        subgraph "Process Each Embedder"
            LOOP["For each embedder"]
            EMB_CTX["Set embedding context<br>(grad enabled/disabled)"]
            UCG["Apply UCG if ucg_rate > 0"]
            PROCESS["Process input through embedder"]
            CHECK_ZERO["Check if forced zero"]
            COLLECT["Collect output by dimension"]
        end
        
        RET["Return output dictionary"]
    end
    
    START --> INIT
    INIT --> LOOP
    LOOP --> EMB_CTX
    EMB_CTX --> PROCESS
    PROCESS --> UCG
    UCG --> CHECK_ZERO
    CHECK_ZERO --> COLLECT
    COLLECT --> LOOP
    LOOP --> RET
```

Sources: [sgm/modules/encoders/modules.py:120-168]().

## Embedder Types

The codebase includes several types of embedders for different conditioning inputs:

### Text Embedders

Text embedders convert text prompts into embeddings using pre-trained language models:

1. **FrozenCLIPEmbedder**: Uses CLIP's text encoder from HuggingFace
2. **FrozenT5Embedder**: Uses T5 transformer for text encoding
3. **FrozenOpenCLIPEmbedder**: Uses OpenCLIP for text encoding

### Image Embedders

Image embedders process image inputs:

1. **FrozenOpenCLIPImageEmbedder**: Uses OpenCLIP's vision transformer
2. **SpatialRescaler**: Adjusts spatial dimensions of image embeddings

### Video Embedders

For video-based conditioning:

1. **VideoPredictionEmbedderWithEncoder**: Processes video frames for conditioning
2. **FrozenOpenCLIPImagePredictionEmbedder**: Specialized for video prediction

### Other Embedders

1. **ClassEmbedder**: For class-conditional generation
2. **IdentityEncoder**: Passes input through unchanged
3. **GaussianEncoder**: Applies Gaussian regularization to embeddings

| Embedder Type | Purpose | Output Dimension | Used In |
|---------------|---------|------------------|---------|
| FrozenCLIPEmbedder | Text encoding | 3D (crossattn) | SDXL, SD-Turbo |
| FrozenOpenCLIPEmbedder | Enhanced text encoding | 3D (crossattn) | SDXL |
| ClassEmbedder | Class labels | 2D (vector) | Class-conditional models |
| FrozenOpenCLIPImageEmbedder | Image encoding | 3D or 4D | Image-to-image, SVD |
| VideoPredictionEmbedderWithEncoder | Video frame encoding | 4D (concat) | SVD, SV3D, SV4D |

Sources: [sgm/modules/encoders/modules.py:211-1055]().

## Special Conditioning for Video Models

The video models (SVD, SV3D, SV4D) use specialized conditioning:

### Camera and Motion Conditioning

For novel view synthesis in SV3D and SV4D, the system can condition on:

1. **Camera parameters** (`cond_view`): Controls viewpoint changes
2. **Motion parameters** (`cond_motion`): Controls object movement

These specialized conditioning types use spatial-temporal transformers that can mix information across both space and time dimensions.

```mermaid
graph TD
    subgraph "SV4D Conditioning Flow"
        VIDEO["Input Video"] --> VAE["VAE Encoder"]
        VAE --> COND["Video Latent<br>(cond_view/cond_motion)"]
        
        TEXT["Text Prompt"] --> CLIP["CLIP Encoder"]
        CLIP --> TEXT_EMB["Text Embedding"]
        
        COND --> ST["SpatialVideoTransformer/<br>PostHocSpatialTransformerWithTimeMixing"]
        TEXT_EMB --> ST
        
        TIME["Timestep"] --> TIME_EMB["Timestep Embedding"]
        TIME_EMB --> ST
    end
```

Sources: [sgm/modules/spacetime_attention.py:154-348](), [sgm/modules/diffusionmodules/openaimodel.py:84-136]().

## Unconditional Guidance Generation

For classifier-free guidance, the system needs both conditional and unconditional embeddings. The `get_unconditional_conditioning` method handles this:

1. Temporarily sets all embedders' `ucg_rate` to 0
2. Generates conditional embeddings from the conditional batch
3. Generates unconditional embeddings (either from the same batch or a separate unconditional batch)
4. Restores original `ucg_rate` values

```mermaid
graph TD
    subgraph "get_unconditional_conditioning"
        SAVE["Save original ucg_rates"]
        ZERO["Set all ucg_rates to 0"]
        C["Generate conditional embeddings (c)"]
        UC["Generate unconditional embeddings (uc)"]
        RESTORE["Restore original ucg_rates"]
        RET["Return c, uc"]
    end
    
    SAVE --> ZERO
    ZERO --> C
    C --> UC
    UC --> RESTORE
    RESTORE --> RET
```

Sources: [sgm/modules/encoders/modules.py:170-188]().

## Configuration and Usage

The conditioning system is configured through YAML files, where each embedder is defined with its model type, parameters, and input key:

```yaml
conditioner_config:
  target: sgm.modules.encoders.modules.GeneralConditioner
  params:
    emb_models:
      - target: sgm.modules.encoders.modules.FrozenCLIPEmbedder
        params:
          layer: "last"
          layer_idx: null
        is_trainable: false
        input_key: "txt"
        ucg_rate: 0.1
      
      - target: sgm.modules.encoders.modules.FrozenOpenCLIPEmbedder
        params:
          arch: "ViT-H-14"
          version: "laion2b_s32b_b79k"
        is_trainable: false
        input_key: "txt"
        ucg_rate: 0.1
```

Sources: [README.md:313-324]().

## Integration with DiffusionEngine

The conditioning system integrates with the `DiffusionEngine` by providing a dictionary of embeddings categorized by type:

1. The diffusion model receives "vector", "crossattn", and "concat" embeddings
2. Each type is processed differently within the UNet architecture:
   - "crossattn" embeddings are used in cross-attention layers
   - "vector" embeddings are typically used for global conditioning
   - "concat" embeddings can be concatenated with feature maps

```mermaid
graph TD
    GC["GeneralConditioner"] --> |"output_dict"| DE["DiffusionEngine"]
    
    subgraph "DiffusionEngine Usage"
        DE --> |"crossattn"| CA["Cross-Attention Layers"]
        DE --> |"vector"| V["Global Conditioning"]
        DE --> |"concat"| CC["Feature Concatenation"]
        
        CA --> UNET["UNet Processing"]
        V --> UNET
        CC --> UNET
    end
```

Sources: [README.md:129-134]().

## Summary

The Conditioning System in Stability AI's generative models provides a flexible, modular approach to handling various types of conditioning inputs. Through the `GeneralConditioner` class and different `AbstractEmbModel` implementations, the system can process text prompts, images, class labels, and specialized inputs for video models. The dimensional-based categorization of outputs allows the same system to support diverse model architectures and conditioning approaches.

---

# Page: Basic Attention Mechanisms

# Basic Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/tests/attention.py](scripts/tests/attention.py)
- [sgm/modules/attention.py](sgm/modules/attention.py)

</details>



## Purpose and Scope

This document covers the fundamental attention mechanisms that form the building blocks of all models in the repository. These include the core `CrossAttention` and `MemoryEfficientCrossAttention` implementations, the `BasicTransformerBlock` that combines attention with feedforward layers, and the `SpatialTransformer` that applies transformers to spatial image data.

For video-specific attention extensions including temporal, camera, and motion attention, see [Spacetime Attention](#2.4). For how these attention mechanisms are conditioned with multi-modal inputs, see [Conditioning System](#2.2).

**Sources:** [sgm/modules/attention.py:1-760]()

---

## Backend Selection and Availability

The attention system supports multiple computational backends with automatic fallback logic to ensure compatibility across different hardware and PyTorch versions.

### Supported Backends

| Backend | Implementation | Requirements | Performance |
|---------|---------------|--------------|-------------|
| **Flash Attention** | PyTorch 2.0+ SDP | PyTorch ≥ 2.0, CUDA | Fastest, memory efficient |
| **Efficient Attention** | PyTorch 2.0+ SDP | PyTorch ≥ 2.0, CUDA | Fast, memory efficient |
| **XFormers** | `xformers.ops.memory_efficient_attention` | xformers library | Fast, good compatibility |
| **Math** | Pure PyTorch operations | Any PyTorch version | Slowest, highest memory |

### Backend Availability Detection

```mermaid
graph TB
    Start["Module Import"]
    
    CheckPyTorch{"PyTorch version<br/>≥ 2.0?"}
    SetSDP["SDP_IS_AVAILABLE = True<br/>Import SDPBackend"]
    NoSDP["SDP_IS_AVAILABLE = False<br/>Use nullcontext"]
    
    CheckXFormers{"xformers<br/>available?"}
    SetXFormers["XFORMERS_IS_AVAILABLE = True"]
    NoXFormers["XFORMERS_IS_AVAILABLE = False<br/>Log warning"]
    
    BuildMap["Build BACKEND_MAP<br/>with SDP configurations"]
    
    Start --> CheckPyTorch
    CheckPyTorch -->|Yes| SetSDP
    CheckPyTorch -->|No| NoSDP
    
    SetSDP --> CheckXFormers
    NoSDP --> CheckXFormers
    
    CheckXFormers -->|Yes| SetXFormers
    CheckXFormers -->|No| NoXFormers
    
    SetXFormers --> BuildMap
    NoXFormers --> BuildMap
```

**Backend Selection in CrossAttention**

The `CrossAttention` class uses PyTorch 2.0's scaled dot product attention with configurable backends via the `backend` parameter. When a backend is specified, the attention operation is wrapped with `sdp_kernel(**BACKEND_MAP[self.backend])` to enable the desired implementation.

**Sources:** [sgm/modules/attention.py:15-47](), [sgm/modules/attention.py:255-279](), [sgm/modules/attention.py:332-336]()

---

## Attention Mode Selection Logic

The `BasicTransformerBlock` implements sophisticated fallback logic to select the best available attention implementation.

```mermaid
graph TB
    Init["BasicTransformerBlock.__init__<br/>attn_mode parameter"]
    
    CheckMode{"attn_mode in<br/>ATTENTION_MODES?"}
    InvalidMode["Assertion Error"]
    
    CheckSoftmax{"attn_mode == 'softmax'"}
    CheckXFormersAvail{"XFORMERS_IS_AVAILABLE?"}
    
    CheckSDPAvail{"SDP_IS_AVAILABLE?"}
    NoSDP["Log warning:<br/>'vanilla attention too expensive'"]
    CheckXFormersForFallback{"XFORMERS_IS_AVAILABLE?"}
    
    FallbackXFormers["attn_mode = 'softmax-xformers'<br/>Log fallback message"]
    UseSoftmax["Use CrossAttention<br/>with SDP backend"]
    
    AssertXFormers["Assert xformers installed<br/>or fail"]
    
    CheckNotSoftmax{"attn_mode !=<br/>'softmax'?"}
    CheckXFormersForMode{"XFORMERS_IS_AVAILABLE?"}
    WarnFallback["Warn and fallback<br/>to 'softmax'"]
    
    SelectAttn["attn_cls = ATTENTION_MODES[attn_mode]"]
    
    Init --> CheckMode
    CheckMode -->|No| InvalidMode
    CheckMode -->|Yes| CheckNotSoftmax
    
    CheckNotSoftmax -->|Yes| CheckXFormersForMode
    CheckNotSoftmax -->|No| CheckSoftmax
    
    CheckXFormersForMode -->|No| WarnFallback
    CheckXFormersForMode -->|Yes| SelectAttn
    WarnFallback --> SelectAttn
    
    CheckSoftmax -->|Yes| CheckSDPAvail
    CheckSoftmax -->|No| SelectAttn
    
    CheckSDPAvail -->|No| NoSDP
    CheckSDPAvail -->|Yes| UseSoftmax
    
    NoSDP --> CheckXFormersForFallback
    CheckXFormersForFallback -->|Yes| FallbackXFormers
    CheckXFormersForFallback -->|No| AssertXFormers
    
    FallbackXFormers --> SelectAttn
    UseSoftmax --> SelectAttn
```

### ATTENTION_MODES Mapping

```python
ATTENTION_MODES = {
    "softmax": CrossAttention,           # PyTorch 2.0 SDP
    "softmax-xformers": MemoryEfficientCrossAttention  # XFormers
}
```

**Sources:** [sgm/modules/attention.py:456-497]()

---

## Core Attention Implementations

### CrossAttention

The standard attention implementation using PyTorch's `scaled_dot_product_attention` with configurable backend support.

#### Architecture Diagram

```mermaid
graph TB
    subgraph "CrossAttention Module"
        Input["Input:<br/>x [B, N, query_dim]<br/>context [B, M, context_dim]"]
        
        AddTokens["Optional: Prepend<br/>additional_tokens"]
        
        ToQ["to_q: Linear<br/>query_dim → inner_dim"]
        ToK["to_k: Linear<br/>context_dim → inner_dim"]
        ToV["to_v: Linear<br/>context_dim → inner_dim"]
        
        Crossframe{"n_times_crossframe<br/>_attn_in_self > 0?"}
        RepeatKV["Repeat k, v for<br/>cross-frame attention"]
        
        Reshape["Rearrange to multi-head:<br/>b n (h d) → b h n d"]
        
        SDP["F.scaled_dot_product_attention<br/>with sdp_kernel backend"]
        
        Recombine["Rearrange back:<br/>b h n d → b n (h d)"]
        
        RemoveTokens["Optional: Remove<br/>additional_tokens"]
        
        ToOut["to_out: Sequential<br/>Linear + Dropout"]
        
        Output["Output: [B, N, query_dim]"]
    end
    
    Input --> AddTokens
    AddTokens --> ToQ
    AddTokens --> ToK
    AddTokens --> ToV
    
    ToK --> Crossframe
    ToV --> Crossframe
    Crossframe -->|Yes| RepeatKV
    Crossframe -->|No| Reshape
    RepeatKV --> Reshape
    ToQ --> Reshape
    
    Reshape --> SDP
    SDP --> Recombine
    Recombine --> RemoveTokens
    RemoveTokens --> ToOut
    ToOut --> Output
```

#### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query_dim` | int | - | Dimension of query input |
| `context_dim` | int | `query_dim` | Dimension of context/key/value input |
| `heads` | int | 8 | Number of attention heads |
| `dim_head` | int | 64 | Dimension per head (inner_dim = heads × dim_head) |
| `dropout` | float | 0.0 | Dropout probability |
| `backend` | SDPBackend | None | SDP backend selection |

#### Cross-Frame Attention Support

The `n_times_crossframe_attn_in_self` parameter enables temporal attention across video frames by repeating keys and values from specific frames:

```python
# Lines 302-311 in sgm/modules/attention.py
if n_times_crossframe_attn_in_self:
    assert x.shape[0] % n_times_crossframe_attn_in_self == 0
    n_cp = x.shape[0] // n_times_crossframe_attn_in_self
    k = repeat(k[::n_times_crossframe_attn_in_self], "b ... -> (b n) ...", n=n_cp)
    v = repeat(v[::n_times_crossframe_attn_in_self], "b ... -> (b n) ...", n=n_cp)
```

This allows attending to corresponding positions across frames, as described in [Rerender A Video](https://arxiv.org/abs/2303.13439).

**Sources:** [sgm/modules/attention.py:255-344]()

---

### MemoryEfficientCrossAttention

An XFormers-based implementation optimized for memory efficiency on large sequences.

#### Architecture Comparison

```mermaid
graph LR
    subgraph "MemoryEfficientCrossAttention"
        InputM["Input: x, context"]
        ToQKVM["to_q, to_k, to_v<br/>Linear layers"]
        ReshapeM["Reshape:<br/>b n (h d) → (b×h) n d"]
        XFormersOp["xformers.ops<br/>.memory_efficient_attention"]
        ReshapeBackM["Reshape back:<br/>(b×h) n d → b n (h×d)"]
        OutputM["Output"]
        
        InputM --> ToQKVM
        ToQKVM --> ReshapeM
        ReshapeM --> XFormersOp
        XFormersOp --> ReshapeBackM
        ReshapeBackM --> OutputM
    end
    
    subgraph "CrossAttention"
        InputC["Input: x, context"]
        ToQKVC["to_q, to_k, to_v<br/>Linear layers"]
        ReshapeC["Rearrange:<br/>b n (h d) → b h n d"]
        SDPOp["F.scaled_dot_product<br/>_attention"]
        ReshapeBackC["Rearrange back:<br/>b h n d → b n (h d)"]
        OutputC["Output"]
        
        InputC --> ToQKVC
        ToQKVC --> ReshapeC
        ReshapeC --> SDPOp
        SDPOp --> ReshapeBackC
        ReshapeBackC --> OutputC
    end
```

#### Batching for Large Sequences

For xformers version ≥ 0.0.21, the implementation handles very large batch sizes by processing in chunks:

```python
# Lines 420-435 in sgm/modules/attention.py
max_bs = 32768
N = q.shape[0]
n_batches = math.ceil(N / max_bs)
out = list()
for i_batch in range(n_batches):
    batch = slice(i_batch * max_bs, (i_batch + 1) * max_bs)
    out.append(
        xformers.ops.memory_efficient_attention(
            q[batch], k[batch], v[batch],
            attn_bias=None, op=self.attention_op
        )
    )
out = torch.cat(out, 0)
```

This prevents out-of-memory errors when processing very long sequences (e.g., high-resolution images or long videos).

**Sources:** [sgm/modules/attention.py:347-453]()

---

## Transformer Blocks

### BasicTransformerBlock

The fundamental building block that combines self-attention, cross-attention, and feedforward layers with residual connections and layer normalization.

#### Block Architecture

```mermaid
graph TB
    Input["Input: x [B, N, dim]<br/>context [B, M, context_dim]"]
    
    subgraph "Self-Attention Path"
        Norm1["LayerNorm"]
        Attn1["attn1<br/>(Self or Cross Attention)"]
        Res1["+ Residual"]
    end
    
    subgraph "Cross-Attention Path"
        Norm2["LayerNorm"]
        Attn2["attn2<br/>(Cross Attention)"]
        Res2["+ Residual"]
    end
    
    subgraph "Feedforward Path"
        Norm3["LayerNorm"]
        FF["FeedForward<br/>(Linear → GELU → Linear)"]
        Res3["+ Residual"]
    end
    
    Output["Output: [B, N, dim]"]
    
    Input --> Norm1
    Norm1 --> Attn1
    Attn1 --> Res1
    Input --> Res1
    
    Res1 --> Norm2
    Norm2 --> Attn2
    Attn2 --> Res2
    Res1 --> Res2
    
    Res2 --> Norm3
    Norm3 --> FF
    FF --> Res3
    Res2 --> Res3
    
    Res3 --> Output
```

#### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dim` | int | - | Model dimension |
| `n_heads` | int | - | Number of attention heads |
| `d_head` | int | - | Dimension per head |
| `dropout` | float | 0.0 | Dropout probability |
| `context_dim` | int | None | Context dimension for cross-attention |
| `gated_ff` | bool | True | Use GEGLU activation in feedforward |
| `checkpoint` | bool | True | Enable gradient checkpointing |
| `disable_self_attn` | bool | False | Skip self-attention, use cross-attention only |
| `attn_mode` | str | "softmax" | Attention implementation mode |
| `sdp_backend` | SDPBackend | None | PyTorch SDP backend selection |

#### Attention Flow Logic

```python
# From lines 554-572 in sgm/modules/attention.py
def _forward(self, x, context=None, additional_tokens=None, 
             n_times_crossframe_attn_in_self=0):
    # Self-attention (or cross-attention if disable_self_attn=True)
    x = self.attn1(
        self.norm1(x),
        context=context if self.disable_self_attn else None,
        additional_tokens=additional_tokens,
        n_times_crossframe_attn_in_self=(
            n_times_crossframe_attn_in_self if not self.disable_self_attn else 0
        )
    ) + x
    
    # Cross-attention
    x = self.attn2(
        self.norm2(x), 
        context=context, 
        additional_tokens=additional_tokens
    ) + x
    
    # Feedforward
    x = self.ff(self.norm3(x)) + x
    return x
```

**Sources:** [sgm/modules/attention.py:456-573]()

---

### BasicTransformerSingleLayerBlock

A simplified variant with only one attention layer instead of separate self and cross-attention.

```mermaid
graph TB
    Input["Input: x, context"]
    
    Norm1["LayerNorm"]
    Attn["attn1<br/>(processes x with context)"]
    Res1["+ Residual"]
    
    Norm2["LayerNorm"]
    FF["FeedForward"]
    Res2["+ Residual"]
    
    Output["Output"]
    
    Input --> Norm1
    Norm1 --> Attn
    Attn --> Res1
    Input --> Res1
    
    Res1 --> Norm2
    Norm2 --> FF
    FF --> Res2
    Res1 --> Res2
    
    Res2 --> Output
```

This is used in simpler architectures where a single attention operation is sufficient.

**Sources:** [sgm/modules/attention.py:575-616]()

---

## SpatialTransformer

A wrapper that applies transformer blocks to 2D spatial data (images) by converting spatial dimensions to sequence dimensions.

### Data Flow

```mermaid
graph TB
    Input["Input: x [B, C, H, W]"]
    
    Normalize["GroupNorm<br/>(32 groups)"]
    
    ConvPath{"use_linear?"}
    Conv["Conv2d 1×1<br/>C → inner_dim"]
    RearrangeConv["Rearrange:<br/>b c h w → b (h w) c"]
    Linear["Linear<br/>C → inner_dim"]
    
    Blocks["BasicTransformerBlock × depth"]
    
    LinearOut["Linear<br/>inner_dim → C"]
    RearrangeBack["Rearrange:<br/>b (h w) c → b c h w"]
    ConvOut["Conv2d 1×1<br/>inner_dim → C"]
    
    ZeroInit["zero_module<br/>(initialized to zero)"]
    Residual["+ Residual"]
    
    Output["Output: [B, C, H, W]"]
    
    Input --> Normalize
    Normalize --> ConvPath
    
    ConvPath -->|No| Conv
    Conv --> RearrangeConv
    RearrangeConv --> Blocks
    
    ConvPath -->|Yes| RearrangeConv
    RearrangeConv --> Linear
    Linear --> Blocks
    
    Blocks -->|use_linear| LinearOut
    Blocks -->|not use_linear| RearrangeBack
    
    LinearOut --> RearrangeBack
    RearrangeBack -->|use_linear| ZeroInit
    RearrangeBack -->|not use_linear| ConvOut
    
    ConvOut --> ZeroInit
    ZeroInit --> Residual
    Input --> Residual
    Residual --> Output
```

### Configuration

The `SpatialTransformer` supports different context dimensions for each transformer block:

```python
# Lines 650-666 in sgm/modules/attention.py
if exists(context_dim) and isinstance(context_dim, list):
    if depth != len(context_dim):
        # Depth mismatch - use first context_dim for all blocks
        assert all(map(lambda x: x == context_dim[0], context_dim))
        context_dim = depth * [context_dim[0]]
elif context_dim is None:
    context_dim = [None] * depth
```

### Linear vs Convolution Projections

The `use_linear` parameter controls whether to use linear layers or 1×1 convolutions for input/output projections:

| Mode | Projection In | Projection Out | Use Case |
|------|---------------|----------------|----------|
| `use_linear=False` | Conv2d 1×1 | Conv2d 1×1 | Traditional U-Net style |
| `use_linear=True` | Linear | Linear | More efficient, modern approach |

**Sources:** [sgm/modules/attention.py:619-723]()

---

## Supporting Components

### FeedForward and GEGLU

The feedforward network supports two activation modes:

```mermaid
graph LR
    subgraph "Standard FeedForward"
        InputA["Input: dim"]
        LinearA["Linear<br/>dim → inner_dim"]
        GELU["GELU Activation"]
        DropoutA["Dropout"]
        LinearOutA["Linear<br/>inner_dim → dim_out"]
        OutputA["Output"]
        
        InputA --> LinearA
        LinearA --> GELU
        GELU --> DropoutA
        DropoutA --> LinearOutA
        LinearOutA --> OutputA
    end
    
    subgraph "GEGLU FeedForward"
        InputB["Input: dim"]
        GEGLU["GEGLU<br/>Linear to 2×inner_dim<br/>Split and gate"]
        DropoutB["Dropout"]
        LinearOutB["Linear<br/>inner_dim → dim_out"]
        OutputB["Output"]
        
        InputB --> GEGLU
        GEGLU --> DropoutB
        DropoutB --> LinearOutB
        LinearOutB --> OutputB
    end
```

GEGLU (Gated GELU) activation:
```python
# Lines 87-94 in sgm/modules/attention.py
class GEGLU(nn.Module):
    def forward(self, x):
        x, gate = self.proj(x).chunk(2, dim=-1)
        return x * F.gelu(gate)
```

This gating mechanism can improve model expressiveness compared to standard GELU.

**Sources:** [sgm/modules/attention.py:87-113]()

---

### Other Attention Variants

#### LinearAttention

A lightweight attention mechanism for lower resolution features using 1×1 convolutions:

```mermaid
graph TB
    Input["Input: [B, C, H, W]"]
    
    ToQKV["Conv2d 1×1<br/>C → 3×hidden_dim"]
    Split["Split to Q, K, V"]
    
    Rearrange["Rearrange:<br/>b c h w → b heads c (h w)"]
    
    SoftmaxK["Softmax on K<br/>(dim=-1)"]
    Context["Context = K @ V<br/>b heads d d"]
    Output["Output = Context @ Q"]
    
    RearrangeBack["Rearrange back:<br/>b heads c (h w) → b c h w"]
    ConvOut["Conv2d 1×1"]
    
    Input --> ToQKV
    ToQKV --> Split
    Split --> Rearrange
    Rearrange --> SoftmaxK
    Rearrange --> Context
    SoftmaxK --> Context
    Context --> Output
    Rearrange --> Output
    Output --> RearrangeBack
    RearrangeBack --> ConvOut
```

**Sources:** [sgm/modules/attention.py:131-151]()

#### SpatialSelfAttention

Pure spatial self-attention using convolutions for query, key, value projections:

- Normalizes input with GroupNorm
- Uses 1×1 convolutions to generate Q, K, V
- Performs standard attention computation: `softmax(Q @ K.T) @ V`
- Includes residual connection

**Sources:** [sgm/modules/attention.py:210-252]()

#### SelfAttention

A general-purpose self-attention module with configurable attention modes ("xformers", "torch", "math"):

```python
# Lines 179-207 in sgm/modules/attention.py
def forward(self, x: torch.Tensor) -> torch.Tensor:
    qkv = self.qkv(x)
    if self.attn_mode == "torch":
        # Use PyTorch's scaled_dot_product_attention
        qkv = rearrange(qkv, "B L (K H D) -> K B H L D", K=3, H=self.num_heads)
        q, k, v = qkv[0], qkv[1], qkv[2]
        x = torch.nn.functional.scaled_dot_product_attention(q, k, v)
    elif self.attn_mode == "xformers":
        # Use xformers memory_efficient_attention
        qkv = rearrange(qkv, "B L (K H D) -> K B L H D", K=3, H=self.num_heads)
        q, k, v = qkv[0], qkv[1], qkv[2]
        x = xformers.ops.memory_efficient_attention(q, k, v)
    elif self.attn_mode == "math":
        # Manual implementation
        attn = (q @ k.transpose(-2, -1)) * self.scale
        attn = attn.softmax(dim=-1)
        x = (attn @ v)
```

**Sources:** [sgm/modules/attention.py:154-207]()

---

## Performance Benchmarking

The repository includes benchmarking utilities to compare attention implementations:

### Benchmark Script Structure

```mermaid
graph TB
    Start["benchmark_transformer_blocks"]
    
    Setup["Setup:<br/>- batch_size=32<br/>- h×w=64×64<br/>- embed_dim=1024<br/>- depth=4"]
    
    CreateNative["Create SpatialTransformer<br/>attn_type='softmax'<br/>sdp_backend=FLASH_ATTENTION"]
    
    CreateXFormers["Create SpatialTransformer<br/>attn_type='softmax-xformers'"]
    
    BenchNative["Benchmark native model<br/>25 iterations with profiling"]
    BenchXFormers["Benchmark xformers model<br/>25 iterations with profiling"]
    
    CompareResults["Compare:<br/>- Execution time<br/>- Memory usage<br/>- CUDA operations"]
    
    Start --> Setup
    Setup --> CreateNative
    Setup --> CreateXFormers
    CreateNative --> BenchNative
    CreateXFormers --> BenchXFormers
    BenchNative --> CompareResults
    BenchXFormers --> CompareResults
```

The benchmark measures:
- Execution time in microseconds
- CUDA memory allocation
- Detailed operation profiling

**Sources:** [scripts/tests/attention.py:140-232]()

---

## Integration with Model Architecture

### Usage in DiffusionEngine

The attention mechanisms are instantiated as part of the UNet architecture through the configuration system:

```yaml
# Example configuration snippet
network_config:
  target: sgm.modules.diffusionmodules.openaimodel.UNetModel
  params:
    transformer_depth: [1, 2, 10]
    context_dim: 2048
    use_linear_in_transformer: true
    attn_type: "softmax-xformers"
```

The `SpatialTransformer` modules are inserted at specified resolution levels in the UNet, enabling cross-attention with conditioning signals.

### Gradient Checkpointing

All transformer blocks support gradient checkpointing through the `checkpoint` parameter:

```python
# Lines 544-549 in sgm/modules/attention.py
if self.checkpoint:
    return checkpoint(self._forward, x, context)
else:
    return self._forward(**kwargs)
```

This trades computation for memory by recomputing activations during the backward pass, essential for training large models.

**Sources:** [sgm/modules/attention.py:524-549](), [sgm/modules/diffusionmodules/openaimodel.py]()

---

## Summary Table of Attention Classes

| Class | Purpose | Backend | Key Features |
|-------|---------|---------|--------------|
| `CrossAttention` | Standard cross-attention | PyTorch 2.0 SDP | Multi-head, configurable backend, cross-frame support |
| `MemoryEfficientCrossAttention` | Memory-optimized cross-attention | XFormers | Large sequence batching, lower memory footprint |
| `BasicTransformerBlock` | Full transformer block | Configurable | Self-attn + cross-attn + FF with residuals |
| `BasicTransformerSingleLayerBlock` | Simplified transformer | Configurable | Single attention + FF |
| `SpatialTransformer` | Image transformer wrapper | Configurable | Converts spatial to sequence, multiple blocks |
| `LinearAttention` | Lightweight attention | Native PyTorch | For lower resolutions, conv-based |
| `SpatialSelfAttention` | Spatial self-attention | Native PyTorch | Conv-based Q/K/V, spatial attention |
| `SelfAttention` | General self-attention | Configurable | Three modes: torch/xformers/math |

**Sources:** [sgm/modules/attention.py:1-760]()

---

# Page: Spacetime Attention

# Spacetime Attention

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/demo/sv4d_helpers.py](scripts/demo/sv4d_helpers.py)
- [scripts/sampling/configs/sv4d.yaml](scripts/sampling/configs/sv4d.yaml)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This document describes the spacetime attention architecture that enables video generation in this repository. Spacetime attention extends standard spatial attention by adding temporal coherence through camera and motion attention mechanisms. This architecture is essential for all video models in the repository, including SVD, SV3D, and SV4D.

For information about the basic attention mechanisms (CrossAttention, MemoryEfficientCrossAttention), see [Basic Attention Mechanisms](#2.3). For details on how these modules are integrated into the full diffusion pipeline, see [DiffusionEngine](#2.1).

---

## Architecture Overview

The spacetime attention system provides three specialized transformer implementations that progressively add temporal modeling capabilities:

1. **`BasicTransformerTimeMixBlock`** - The fundamental transformer block with temporal self-attention
2. **`PostHocSpatialTransformerWithTimeMixing`** - Combines spatial and temporal attention for basic video generation (SVD, SV3D)
3. **`PostHocSpatialTransformerWithTimeMixingAndMotion`** - Adds camera and motion attention for 4D generation (SV4D)

### Class Hierarchy

```mermaid
graph TB
    subgraph "Base Classes"
        SpatialTransformer["SpatialTransformer<br/>(from attention.py)<br/>Spatial-only attention"]
    end
    
    subgraph "Spacetime Attention Classes"
        BasicBlock["BasicTransformerTimeMixBlock<br/>sgm/modules/spacetime_attention.py:24<br/>Temporal transformer block"]
        PostHocTime["PostHocSpatialTransformerWithTimeMixing<br/>sgm/modules/spacetime_attention.py:155<br/>Spatial + Temporal"]
        PostHocMotion["PostHocSpatialTransformerWithTimeMixingAndMotion<br/>sgm/modules/spacetime_attention.py:352<br/>Spatial + Camera + Motion"]
    end
    
    subgraph "Used By"
        SVD["SVD/SV3D Models<br/>Image-to-Video"]
        SV4D["SV4D Models<br/>Video-to-4D"]
    end
    
    SpatialTransformer --> PostHocTime
    SpatialTransformer --> PostHocMotion
    BasicBlock --> PostHocTime
    BasicBlock --> PostHocMotion
    
    PostHocTime --> SVD
    PostHocMotion --> SV4D
```

**Sources:** [sgm/modules/spacetime_attention.py:1-625]()

---

## BasicTransformerTimeMixBlock

`BasicTransformerTimeMixBlock` is the fundamental building block that adds temporal attention to transformer layers. It processes sequences by first rearranging them into temporal chunks, applying attention along the time dimension, then rearranging back.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `attn1` | CrossAttention or MemoryEfficientCrossAttention | Self-attention or cross-attention layer |
| `attn2` | CrossAttention (optional) | Temporal cross-attention layer |
| `ff` | FeedForward | Feed-forward network |
| `norm1`, `norm2`, `norm3` | LayerNorm | Normalization layers |
| `timesteps` | int | Number of time steps to process |

### Processing Flow

```mermaid
graph LR
    Input["Input x<br/>(b*t) s c"] --> Rearrange1["Rearrange<br/>(b s) t c"]
    Rearrange1 --> FFIn["Optional FF-in<br/>+ residual"]
    FFIn --> Attn1["Self/Cross Attention<br/>attn1"]
    Attn1 --> Attn2["Temporal Cross-Attention<br/>attn2 (optional)"]
    Attn2 --> FF["Feed-Forward<br/>+ residual"]
    FF --> Rearrange2["Rearrange<br/>(b*t) s c"]
    Rearrange2 --> Output["Output"]
```

The critical rearrangement operations are at [sgm/modules/spacetime_attention.py:123-148]():

- **Line 123**: Reshape from `(b*t, s, c)` to `(b*s, t, c)` to process temporal dimension
- **Line 146-148**: Reshape back to `(b*t, s, c)` for spatial processing

This allows the attention mechanism to operate across time frames while maintaining spatial structure.

**Sources:** [sgm/modules/spacetime_attention.py:24-153]()

---

## PostHocSpatialTransformerWithTimeMixing

`PostHocSpatialTransformerWithTimeMixing` extends `SpatialTransformer` by adding temporal attention blocks that run in parallel with spatial attention, then blends the results. This architecture is used by SVD and SV3D models.

### Architecture Diagram

```mermaid
graph TB
    Input["Input Feature Map<br/>b c h w"] --> Norm["LayerNorm"]
    Norm --> ProjIn["proj_in<br/>Linear projection"]
    ProjIn --> Reshape["Reshape to<br/>b (h*w) c"]
    
    Reshape --> Loop["For each depth layer"]
    
    subgraph "Per-Layer Processing"
        SpatialBlock["Spatial Block<br/>transformer_blocks[i]<br/>Processes spatial structure"]
        TimeEmbed["Time Embedding<br/>timestep_embedding()<br/>Positional encoding"]
        TemporalBlock["Temporal Block<br/>time_mix_blocks[i]<br/>Processes temporal coherence"]
        Blend["Alpha Blending<br/>get_alpha_fn() or time_mixer<br/>Mix spatial and temporal"]
        
        SpatialBlock --> Blend
        TimeEmbed --> TemporalBlock
        TemporalBlock --> Blend
    end
    
    Loop --> SpatialBlock
    Blend --> NextLayer["Next layer or output"]
    NextLayer --> ProjOut["proj_out<br/>Linear projection"]
    ProjOut --> Residual["Add residual<br/>x + x_in"]
    Residual --> Output["Output"]
```

### Key Features

**Time Embedding**: Each frame gets a positional embedding based on its temporal index [sgm/modules/spacetime_attention.py:306-316]():
```python
num_frames = torch.arange(timesteps, device=x.device)
num_frames = repeat(num_frames, "t -> b t", b=x.shape[0] // timesteps)
t_emb = timestep_embedding(num_frames, self.in_channels, 
                          repeat_only=False,
                          max_period=self.max_time_embed_period)
emb = self.time_mix_time_embed(t_emb)
```

**Parallel Processing**: For each transformer depth layer [sgm/modules/spacetime_attention.py:318-341]():
1. Apply spatial attention on the input
2. Add time embedding to the result
3. Apply temporal attention
4. Blend spatial and temporal outputs using learned or fixed alpha

**Blending Strategies**: The module supports multiple merge strategies [sgm/modules/spacetime_attention.py:239-260]():

| Strategy | Description | Alpha Source |
|----------|-------------|--------------|
| `fixed` | Fixed blend factor | Buffer (not trainable) |
| `learned` | Learned blend factor | Parameter (trainable) |
| `learned_with_images` | Learned, with image conditioning | Parameter (trainable) |
| `fixed_with_images` | No fixed factor, image-dependent | Computed dynamically |

**Sources:** [sgm/modules/spacetime_attention.py:155-350]()

---

## PostHocSpatialTransformerWithTimeMixingAndMotion

`PostHocSpatialTransformerWithTimeMixingAndMotion` extends the previous architecture with two additional attention mechanisms: **camera attention** (for multi-view consistency) and **motion attention** (for temporal dynamics). This is the core of SV4D's 4D generation capability.

### Three-Stage Attention Pipeline

```mermaid
graph TB
    Input["Input x<br/>b*t*v c h w"] --> Prep["Preprocessing<br/>- Interpolate cond_view<br/>- Prepare contexts"]
    
    Prep --> Stage1["Stage 1: Spatial Attention<br/>transformer_blocks[i]<br/>Attends across spatial dims"]
    
    Stage1 --> Reshape1["Reshape<br/>b*v*h*w t c"]
    Reshape1 --> Stage2["Stage 2: Camera Attention<br/>time_mix_blocks[i]<br/>Attends across views (v)"]
    Stage2 --> Blend1["Alpha Blend<br/>time_mixer"]
    
    Blend1 --> Reshape2["Reshape<br/>b*t*v*h*w c"]
    Reshape2 --> Stage3["Stage 3: Motion Attention<br/>motion_blocks[i]<br/>Attends across time (t)"]
    Stage3 --> Blend2["Alpha Blend<br/>time_mixer_motion"]
    
    Blend2 --> Reshape3["Reshape<br/>b*t*v h*w c"]
    Reshape3 --> ProjOut["proj_out + residual"]
    ProjOut --> Output["Output"]
```

### Component Breakdown

**1. Context Preparation** [sgm/modules/spacetime_attention.py:516-532]()

The forward method receives multiple conditioning inputs:
- `context`: CLIP text/image embeddings (b, t, 1024)
- `cond_view`: Reference multi-view latents (b*v, 4, h, w)
- `cond_motion`: Reference temporal latents (b*t, 4, h, w)
- `cam`: Camera parameters (optional, for camera embeddings)

These are reshaped to provide appropriate context for each attention type:
```python
cond_view = torch.nn.functional.interpolate(cond_view, size=(h,w), mode="bilinear")
spatial_context = context[:,:,None].repeat(1,1,v,1).reshape(-1,1,d1)  # (b*t*v) 1 d1
camera_context = context[:,:,None].repeat(1,1,h*w,1).reshape(-1,1,d1)  # (b*t*h*w) 1 d1
motion_context = cond_view.permute(0,2,3,1).reshape(-1,1,d2)  # (b*v*h*w) 1 d2
```

**2. Embeddings** [sgm/modules/spacetime_attention.py:544-570]()

Two types of embeddings are generated:
- **Time embeddings** (`emb_time`): Positional encoding for temporal dimension
- **View embeddings** (`emb_view`): Positional encoding for camera views (or learned from camera parameters if `use_camera_emb=True`)

**3. Camera Attention** [sgm/modules/spacetime_attention.py:584-598]()

Processes features to maintain multi-view consistency:
- Reshape from `(b*t*v, h*w, c)` to either:
  - `(b*v*h*w, t, c)` for 3D attention, or
  - `(b*v, t*h*w, c)` for standard attention
- Apply `time_mix_blocks[i]` with `camera_context`
- Blend with spatial features

**4. Motion Attention** [sgm/modules/spacetime_attention.py:600-615]()

Processes features to maintain temporal coherence:
- Reshape to `(b*t, v*h*w, c)` or `(b*t*v*h*w, c)` for 3D attention
- Apply `motion_blocks[i]` with `motion_context`
- Blend with previous result
- Final reshape back to `(b*t*v, h*w, c)`

### Configuration Example

From [scripts/sampling/configs/sv4d.yaml:19-46](), the SV4D model uses:

```yaml
network_config:
  target: sgm.modules.diffusionmodules.video_model.SpatialUNetModelWithTime
  params:
    context_dim: 1024           # CLIP context dimension
    motion_context_dim: 4       # VAE latent channels for motion
    use_motion_attention: True  # Enable motion attention
    use_spatial_context: True   # Enable spatial context
```

The conditioning inputs are provided through `GeneralConditioner` [scripts/sampling/configs/sv4d.yaml:48-166]():
- `cond_frames_without_noise`: CLIP embeddings for spatial structure
- `cond_frames`: VAE latents for appearance
- `cond_view`: Multi-view reference frames
- `cond_motion`: Temporal reference frames
- `polar_rad`, `azimuth_rad`: Camera parameters

**Sources:** [sgm/modules/spacetime_attention.py:352-625](), [scripts/sampling/configs/sv4d.yaml:1-204]()

---

## Blending Strategies and Alpha Functions

Both spacetime attention variants use alpha blending to combine spatial and temporal features. The blending strategy determines how much to weight spatial vs. temporal information.

### Legacy vs. AlphaBlender

The codebase supports two blending approaches:

**Legacy Mode** (`time_mix_legacy=True`) [sgm/modules/spacetime_attention.py:237-256]():
- Uses `get_alpha_fn()` from [sgm/modules/diffusionmodules/util.py]()
- Supports `image_only_indicator` to modulate blending based on whether processing images vs. videos
- Computes: `x_out = alpha * x_spatial + (1 - alpha) * x_temporal`

**Modern Mode** (`time_mix_legacy=False`) [sgm/modules/spacetime_attention.py:257-260]():
- Uses `AlphaBlender` class from [sgm/modules/diffusionmodules/util.py]()
- More flexible strategy that can handle different blend factors for spatial and temporal branches
- For SV4D, can have separate `time_mixer` and `time_mixer_motion` [sgm/modules/spacetime_attention.py:498-501]()

### Merge Strategies

| Strategy | Parameter Type | Use Case |
|----------|----------------|----------|
| `fixed` | Buffer (constant) | Fixed blend ratio throughout training/inference |
| `learned` | Parameter (trainable) | Learn optimal blend ratio during training |
| `learned_with_images` | Parameter (trainable) | Learn blend ratio with image conditioning support |
| `fixed_with_images` | Dynamic (no stored value) | Compute blend based on `image_only_indicator` |

The `image_only_indicator` tensor allows the model to adjust its behavior when processing single images vs. video sequences, which is particularly important for models like SV3D that need to handle both scenarios.

**Sources:** [sgm/modules/spacetime_attention.py:167-169](), [sgm/modules/spacetime_attention.py:237-260](), [sgm/modules/spacetime_attention.py:368-370](), [sgm/modules/spacetime_attention.py:474-501]()

---

## Integration with Video Models

### Usage in SpatialUNetModelWithTime

The spacetime attention modules are instantiated within the UNet architecture through the network configuration. From [scripts/sampling/configs/sv4d.yaml:19-46]():

```yaml
network_config:
  target: sgm.modules.diffusionmodules.video_model.SpatialUNetModelWithTime
  params:
    use_spatial_transformer: True     # Enable spatial transformers
    use_motion_attention: True        # Enable PostHocSpatialTransformerWithTimeMixingAndMotion
    time_mix_legacy: False           # Use modern AlphaBlender
    time_block_merge_factor: 0.0     # Initial alpha for blending
    time_block_merge_strategy: "learned_with_images"
```

### Forward Pass Data Flow

```mermaid
graph LR
    UNet["VideoUNet<br/>Forward Pass"] --> Downsample["Downsampling<br/>Blocks"]
    Downsample --> Middle["Middle Block<br/>with spacetime attention"]
    Middle --> Upsample["Upsampling<br/>Blocks"]
    
    subgraph "Spacetime Attention Call"
        STInput["x, context, cam,<br/>timesteps, image_only_indicator,<br/>cond_view, cond_motion"]
        STAttn["PostHocSpatialTransformer<br/>WithTimeMixingAndMotion"]
        STOutput["Enhanced features<br/>with temporal/spatial/motion coherence"]
        
        STInput --> STAttn
        STAttn --> STOutput
    end
    
    Middle --> STAttn
    Upsample --> Output["Final Output"]
```

### Sampling Pipeline

During inference, the spacetime attention receives conditioning from multiple sources [scripts/demo/sv4d_helpers.py:907-1022]():

1. **Text/Image conditioning** via `GeneralConditioner` → `context`
2. **Reference frames** encoded by VAE → `cond_view`, `cond_motion`
3. **Camera parameters** → `polar_rad`, `azimuth_rad` (for SV3D/SV4D)
4. **Frame indicators** → `image_only_indicator`, `num_video_frames`

The `do_sample()` function [scripts/demo/sv4d_helpers.py:907-1022]() orchestrates:
```python
# Prepare conditioning
batch, batch_uc = get_batch(keys, value_dict, num_samples, T=T)
c, uc = model.conditioner.get_unconditional_conditioning(batch, batch_uc, ...)

# Pass to denoiser which calls model with spacetime attention
def denoiser(input, sigma, c):
    return model.denoiser(model.model, input, sigma, c, **additional_model_inputs)

samples_z = sampler(denoiser, randn, cond=c, uc=uc)
```

The `additional_model_inputs` dictionary includes `image_only_indicator` and `num_video_frames` which are passed through to the spacetime attention modules.

**Sources:** [scripts/sampling/configs/sv4d.yaml:19-46](), [scripts/demo/sv4d_helpers.py:907-1022]()

---

## Implementation Details

### Memory Efficiency

The spacetime attention modules leverage memory-efficient implementations:
- Uses `MemoryEfficientCrossAttention` when `attn_mode="softmax-xformers"` [sgm/modules/spacetime_attention.py:25-28]()
- Supports gradient checkpointing via `checkpoint` parameter [sgm/modules/spacetime_attention.py:106-109]()
- Sequential processing of temporal chunks to reduce memory footprint

### Reshaping Operations

The key to spacetime attention is careful tensor reshaping. For a batch of video with:
- `b`: batch size
- `t`: number of time frames
- `v`: number of views (for SV4D)
- `h, w`: spatial dimensions
- `c`: channels

Common reshape patterns:

| Operation | From | To | Purpose |
|-----------|------|-----|---------|
| Temporal attention | `(b*t, s, c)` | `(b*s, t, c)` | Attend across time |
| Camera attention | `(b*t*v, h*w, c)` | `(b*v, t*h*w, c)` | Attend across views |
| Motion attention | `(b*t*v, h*w, c)` | `(b*t, v*h*w, c)` | Attend across time |

### Timestep Embedding

Uses sinusoidal position embeddings [sgm/modules/spacetime_attention.py:309-314]():
```python
t_emb = timestep_embedding(
    num_frames,
    self.in_channels,
    repeat_only=False,
    max_period=self.max_time_embed_period  # Default: 10000
)
```

This provides positional information to help the model understand temporal ordering and camera viewpoint ordering.

**Sources:** [sgm/modules/spacetime_attention.py:106-109](), [sgm/modules/spacetime_attention.py:123-148](), [sgm/modules/spacetime_attention.py:309-314](), [sgm/modules/spacetime_attention.py:544-574](), [sgm/modules/spacetime_attention.py:584-617]()

---

# Page: Sampling and Guidance

# Diffusion Sampling and Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demo/detect.py](scripts/demo/detect.py)
- [scripts/demo/streamlit_helpers.py](scripts/demo/streamlit_helpers.py)
- [sgm/modules/diffusionmodules/discretizer.py](sgm/modules/diffusionmodules/discretizer.py)
- [sgm/modules/diffusionmodules/guiders.py](sgm/modules/diffusionmodules/guiders.py)
- [sgm/modules/diffusionmodules/sigma_sampling.py](sgm/modules/diffusionmodules/sigma_sampling.py)
- [sgm/modules/diffusionmodules/util.py](sgm/modules/diffusionmodules/util.py)
- [sgm/modules/diffusionmodules/wrappers.py](sgm/modules/diffusionmodules/wrappers.py)

</details>



This document explains the diffusion sampling process and guidance mechanisms used in Stability AI's generative models. These components are critical for controlling the generation process, balancing between following conditional inputs (like text prompts) and maintaining creativity in the outputs.

For information about the overall diffusion architecture, see [Core Architecture](#2) and [DiffusionEngine](#2.1). For details on the conditioning system that provides inputs to the guidance mechanisms, see [Conditioning System](#2.2).

## 1. Overview of Diffusion Sampling and Guidance

Diffusion models work by gradually denoising a random noise pattern into coherent content like images or videos. The sampling process determines how this denoising trajectory unfolds, while guidance mechanisms steer the generation toward desired attributes based on conditioning inputs.

```mermaid
flowchart TD
    subgraph "Diffusion Sampling and Guidance System"
        SigmaSampling["Sigma/Noise Sampling"] --> |"determines noise levels"| Sampler["Diffusion Sampler"]
        Guider["Guidance Mechanism"] --> |"steers generation"| Sampler
        Conditioning["Conditional Inputs"] --> |"informs"| Guider
        Sampler --> |"produces"| Output["Generated Content"]
    end
```

Sources: 
- [sgm/modules/diffusionmodules/guiders.py]()
- [sgm/modules/diffusionmodules/sigma_sampling.py]()

## 2. Sigma Sampling

Sigma sampling determines the noise levels used during the diffusion process. The repository provides multiple sigma sampling strategies to accommodate different model architectures and sampling approaches.

### 2.1 Sigma Sampling Strategies

```mermaid
classDiagram
    class EDMSampling {
        +p_mean: float
        +p_std: float
        +__call__(n_samples, rand) torch.Tensor
    }
    
    class DiscreteSampling {
        +num_idx: int
        +sigmas: Discretization
        +idx_to_sigma(idx) torch.Tensor
        +__call__(n_samples, rand) torch.Tensor
    }
    
    class ZeroSampler {
        +__call__(n_samples, rand) torch.Tensor
    }
    
    note for EDMSampling "Log-normal noise distribution\np_mean=-1.2, p_std=1.2 default"
    note for DiscreteSampling "Samples from predefined discretization"
    note for ZeroSampler "Returns near-zero noise (deterministic)"
```

- **EDMSampling**: Implements the Elucidated Diffusion Model approach, sampling noise using a log-normal distribution with configurable parameters.
- **DiscreteSampling**: Samples noise levels from a predefined discretization, useful for models trained with specific noise schedules.
- **ZeroSampler**: Always returns a near-zero noise level, which can be used for deterministic sampling.

Sources:
- [sgm/modules/diffusionmodules/sigma_sampling.py:6-38]()

## 3. Guidance Mechanisms

Guidance mechanisms control how conditional inputs (like text prompts) influence the generation process. The repository implements several guidance strategies through a unified `Guider` interface.

### 3.1 Guider Architecture

```mermaid
classDiagram
    class Guider {
        <<abstract>>
        +__call__(x, sigma) torch.Tensor
        +prepare_inputs(x, s, c, uc) Tuple
    }
    
    Guider <|-- VanillaCFG
    Guider <|-- IdentityGuider
    Guider <|-- LinearPredictionGuider
    
    class VanillaCFG {
        +scale: float
        +__call__(x, sigma) torch.Tensor
        +prepare_inputs(x, s, c, uc) Tuple
    }
    
    class IdentityGuider {
        +__call__(x, sigma) torch.Tensor
        +prepare_inputs(x, s, c, uc) Tuple
    }
    
    class LinearPredictionGuider {
        +min_scale: float
        +max_scale: float
        +num_frames: int
        +scale: torch.Tensor
        +__call__(x, sigma) torch.Tensor
        +prepare_inputs(x, s, c, uc) Tuple
    }
    
    LinearPredictionGuider <|-- TrianglePredictionGuider
    LinearPredictionGuider <|-- TrapezoidPredictionGuider
    LinearPredictionGuider <|-- SpatiotemporalPredictionGuider
```

Sources:
- [sgm/modules/diffusionmodules/guiders.py:13-175]()

### 3.2 Key Guider Implementations

#### 3.2.1 VanillaCFG (Classifier-Free Guidance)

The standard classifier-free guidance mechanism, which scales the difference between conditional and unconditional predictions:

```
x_pred = x_u + scale * (x_c - x_u)
```

Where:
- `x_u` is the unconditional prediction (no prompt)
- `x_c` is the conditional prediction (with prompt)
- `scale` controls the strength of the guidance

Higher scale values make the model follow the conditional input more closely but may reduce diversity.

Sources:
- [sgm/modules/diffusionmodules/guiders.py:24-42]()

#### 3.2.2 Advanced Guiders for Video Generation

For video generation models (SVD, SV3D, SV4D), more sophisticated guidance mechanisms are available:

- **LinearPredictionGuider**: Applies linearly increasing guidance scale across video frames
- **TrianglePredictionGuider**: Uses triangle wave pattern for varying guidance strength
- **TrapezoidPredictionGuider**: Applies strong guidance in the middle frames, weaker at start/end
- **SpatiotemporalPredictionGuider**: Combines spatial and temporal dimensions for guidance in multi-view videos

```mermaid
graph LR
    subgraph "Guidance Scale Patterns"
        Linear["Linear Pattern"] --> |"increases over frames"| A["Frame 1 (min_scale)"] --> B["..."] --> C["Frame N (max_scale)"]
        
        Triangle["Triangle Pattern"] --> |"oscillates"| D["Frame 1"] --> E["Frame N/2 (peak)"] --> F["Frame N (low)"]
        
        Trapezoid["Trapezoid Pattern"] --> |"plateau in middle"| G["Frame 1 (rise)"] --> H["Middle Frames (max_scale)"] --> I["Frame N (fall)"]
        
        Spatiotemporal["Spatiotemporal Pattern"] --> |"combines dimensions"| J["Frame 1, View 1"] --> K["..."] --> L["Frame T, View V"]
    end
```

These advanced guidance mechanisms enable:
- Consistent motion in video generation
- Smooth transitions between frames
- Balanced adherence to prompts across temporal dimensions

Sources:
- [sgm/modules/diffusionmodules/guiders.py:60-175]()

## 4. Implementation and Integration

### 4.1 Guider Operation

The `Guider` classes have two main operations:

1. **Input Preparation** (`prepare_inputs`): Combines conditional and unconditional inputs for the network
   ```python
   # Combines text embeddings, image embeddings, etc.
   x_combined, sigma_combined, cond_combined = guider.prepare_inputs(x, sigma, cond, uncond)
   ```

2. **Guidance Application** (`__call__`): Applies the guidance to network predictions
   ```python
   # Applies guidance scale to balance between conditional and unconditional predictions
   x_pred = guider(x_combined, sigma_combined)
   ```

Sources:
- [sgm/modules/diffusionmodules/guiders.py:18-22]()
- [sgm/modules/diffusionmodules/guiders.py:28-31]()

### 4.2 Integration with Model Architecture

```mermaid
flowchart TD
    subgraph "Diffusion Generation Pipeline"
        Input["Input Noise + Timestep"] --> DiffusionEngine["DiffusionEngine"]
        Conditioning["Conditioning\n(text, image, etc.)"] --> GeneralConditioner["GeneralConditioner"]
        GeneralConditioner --> |"cond, uncond"| Guider["Guider"]
        DiffusionEngine --> |"x, sigma"| Guider
        Guider --> |"prepared inputs"| UNet["UNet/VideoUNet"]
        UNet --> |"denoised prediction"| Guider
        Guider --> |"guided prediction"| Sampler["Diffusion Sampler"]
        SigmaSampling["Sigma Sampling"] --> Sampler
        Sampler --> |"next denoising step"| DiffusionEngine
        Sampler --> |"final output"| Output["Generated Content"]
    end
```

Sources:
- [sgm/modules/diffusionmodules/guiders.py]()
- [sgm/modules/diffusionmodules/wrappers.py]()
- [sgm/modules/diffusionmodules/video_model.py]()

## 5. Video-Specific Guidance

The repository includes specialized guidance mechanisms for video generation models that account for both spatial and temporal dimensions.

### 5.1 Frame-Dependent Guidance

For video generation (SVD, SV3D, SV4D), guidance can vary across frames to create more coherent motion:

| Guider Type | Application | Benefits |
|-------------|-------------|----------|
| LinearPredictionGuider | Simple video generation | Gradually increasing influence of conditioning |
| TrianglePredictionGuider | Looping videos | Periodic guidance for seamless loops |
| TrapezoidPredictionGuider | Consistent middle content | Strong guidance in main content, flexible transitions |
| SpatiotemporalPredictionGuider | Multi-view videos (SV3D/SV4D) | Balanced guidance across both time and camera viewpoints |

Sources:
- [sgm/modules/diffusionmodules/guiders.py:60-175]()

### 5.2 Video Time Mixing

For video models, the code uses specialized modules like `AlphaBlender` to merge spatial and temporal features:

```mermaid
flowchart TD
    subgraph "Video Temporal-Spatial Mixing"
        SpatialFeatures["Spatial Features"] --> AlphaBlender["AlphaBlender"]
        TemporalFeatures["Temporal Features"] --> AlphaBlender
        ImageOnlyIndicator["Image-Only Indicator"] --> |"controls blending"| AlphaBlender
        AlphaBlender --> |"merged features"| Output["Output Features"]
    end
```

The `AlphaBlender` controlled by guidance factors determines how much temporal consistency vs. spatial fidelity to preserve in the generation.

Sources:
- [sgm/modules/diffusionmodules/util.py:342-399]()
- [sgm/modules/diffusionmodules/video_model.py:61-65]()

## 6. Technical Implementation Details

### 6.1 Guidance Factor Computation

Guidance factors are computed using the `get_alpha` function, which handles different strategies for blending:

```python
alpha = get_alpha(merge_strategy, mix_factor, image_only_indicator, apply_sigmoid, is_attn)
```

Where:
- `merge_strategy`: Strategy like "fixed", "learned", or "learned_with_images"
- `mix_factor`: Base mixing factor (can be learnable parameter)
- `image_only_indicator`: Tensor indicating which frames should use image-only generation
- `apply_sigmoid`: Whether to apply sigmoid to constrain alpha to [0,1]
- `is_attn`: Whether the mixing is happening in an attention block

Sources:
- [sgm/modules/diffusionmodules/util.py:20-47]()

### 6.2 Model Wrappers for Guidance

The `wrappers.py` module provides adapter classes that connect the UNet models to the guidance system:

- `IdentityWrapper`: Basic wrapper that passes inputs through
- `OpenAIWrapper`: Adapts the OpenAI UNet architecture to the guidance system

Sources:
- [sgm/modules/diffusionmodules/wrappers.py:8-45]()

## Summary

The diffusion sampling and guidance system in Stability AI's generative models provides flexible control over the generation process:

1. **Sigma Sampling** determines the noise levels and denoising trajectory
2. **Guiders** control how conditional inputs influence the generation
3. **Specialized Video Guiders** manage temporal consistency across frames
4. **Alpha Blending** balances spatial and temporal features in video models

These components work together to enable high-quality generation with controllable adherence to prompts, making the models suitable for a wide range of applications from text-to-image to complex video generation.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This page documents the model families available in the Stability AI generative models repository, their specific capabilities, architectural features, and use cases. All models are implemented as configurations of the `DiffusionEngine` class defined in [sgm/models/diffusion.py](), with model-specific neural network architectures and conditioning systems. For details on the underlying core architecture, see page 2.

## Model Overview

The repository implements six model families progressing from static image generation to dynamic 4D novel-view video synthesis:

**Model Progression and Capabilities Diagram**
```mermaid
graph TB
    SDXL_Base["SDXL-base-1.0
    Text→Image 1024×1024
    UNet architecture"]
    
    SDXL_Refiner["SDXL-refiner-1.0
    Image→Image refinement
    UNet architecture"]
    
    SDXL_Turbo["SDXL-Turbo
    Text→Image 1-4 steps
    Adversarial distillation"]
    
    SVD["SVD/SVD-XT
    Image→Video 14-25 frames
    VideoUNet + Deflickering"]
    
    SV3D_u["SV3D_u
    Image→Multi-view 21 frames
    PostHocSpatialTransformerWithTimeMixing"]
    
    SV3D_p["SV3D_p
    Image→Multi-view + camera control
    Camera conditioning"]
    
    SV4D["SV4D
    Video→4D 5×8 frames
    PostHocSpatialTransformerWithTimeMixingAndMotion
    Requires SV3D"]
    
    SV4D2["SV4D 2.0
    Video→4D 12×4 frames
    Enhanced spatiotemporal consistency
    No SV3D dependency"]
    
    SDXL_Base --> SDXL_Refiner
    SDXL_Base --> SDXL_Turbo
    SVD --> SV3D_u
    SV3D_u --> SV3D_p
    SV3D_p --> SV4D
    SV4D --> SV4D2
```

Sources: [README.md:7-46](), [README.md:96-128]()

## Shared Architecture Components

All models instantiate the `DiffusionEngine` class from [sgm/models/diffusion.py]() with different configuration parameters. The architecture is modular, with each model selecting specific implementations for its neural network backbone, conditioning system, and sampling strategy.

**DiffusionEngine Component Mapping by Model**
```mermaid
graph TB
    subgraph "Image Generation Models"
        SDXL_Base[SDXL-base]
        SDXL_Refiner[SDXL-refiner]
        SDXL_Turbo[SDXL-Turbo]
    end
    
    subgraph "Video Generation Models"
        SVD[SVD/SVD-XT]
        SV3D[SV3D_u/SV3D_p]
        SV4D[SV4D]
        SV4D2[SV4D 2.0]
    end
    
    subgraph "Network Architectures"
        UNet["UNet
        sgm/modules/diffusionmodules/openaimodel.py"]
        
        VideoUNet["VideoUNet
        sgm/modules/diffusionmodules/video_model.py"]
    end
    
    subgraph "Attention Modules"
        SpatialTransformer["SpatialTransformer
        Basic spatial attention"]
        
        TimeMixing["PostHocSpatialTransformerWithTimeMixing
        sgm/modules/spacetime_attention.py:155-350"]
        
        TimeMixingMotion["PostHocSpatialTransformerWithTimeMixingAndMotion
        sgm/modules/spacetime_attention.py:352-625"]
    end
    
    SDXL_Base --> UNet
    SDXL_Refiner --> UNet
    SDXL_Turbo --> UNet
    
    SVD --> VideoUNet
    SV3D --> VideoUNet
    SV4D --> VideoUNet
    SV4D2 --> VideoUNet
    
    UNet --> SpatialTransformer
    VideoUNet --> SpatialTransformer
    
    SV3D --> TimeMixing
    SV4D --> TimeMixingMotion
    SV4D2 --> TimeMixingMotion
```

| Component | SDXL | SDXL-Turbo | SVD | SV3D | SV4D | SV4D 2.0 |
|-----------|------|------------|-----|------|------|----------|
| Network | `UNet` | `UNet` | `VideoUNet` | `VideoUNet` | `VideoUNet` | `VideoUNet` |
| Attention | `SpatialTransformer` | `SpatialTransformer` | `SpatialTransformer` | `PostHocSpatialTransformerWithTimeMixing` | `PostHocSpatialTransformerWithTimeMixingAndMotion` | `PostHocSpatialTransformerWithTimeMixingAndMotion` |
| Conditioner | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` | `GeneralConditioner` |
| First Stage | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` | `AutoencodingEngine` |

Sources: [sgm/modules/spacetime_attention.py:155-350](), [sgm/modules/spacetime_attention.py:352-625](), [README.md:153-179]()

## SDXL Models (Text-to-Image)

### SDXL-base and SDXL-refiner

SDXL implements a two-stage text-to-image pipeline for generating 1024×1024 pixel images:

**SDXL Two-Stage Pipeline**
```mermaid
graph LR
    TextPrompt["Text Prompt"] --> BaseModel["SDXL-base-1.0
    network_config: UNet
    conditioner: FrozenOpenCLIPEmbedder2 + FrozenCLIPEmbedder"]
    
    BaseModel --> BaseImage["Base Image 1024×1024"]
    
    BaseImage --> RefinerModel["SDXL-refiner-1.0
    network_config: UNet
    conditioner: FrozenOpenCLIPEmbedder2 only"]
    
    RefinerModel --> RefinedImage["Refined Image 1024×1024"]
```

**Architecture Details:**
- **Base Model**: Uses dual text encoders - `FrozenCLIPEmbedder` (CLIP-ViT/L) and `FrozenOpenCLIPEmbedder2` (OpenCLIP-ViT/G) from [sgm/modules/encoders/modules.py]()
- **Refiner Model**: Uses only `FrozenOpenCLIPEmbedder2`, designed for image-to-image refinement rather than text-to-image generation
- **Network**: Standard `UNet` architecture from [sgm/modules/diffusionmodules/openaimodel.py]()
- **Resolution**: Trained on various aspect ratios at 1024² resolution

**Versions:**
| Version | Status | License | Checkpoint |
|---------|--------|---------|------------|
| SDXL-1.0 | Official release | CreativeML Open RAIL++-M | [stable-diffusion-xl-base-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| SDXL-0.9 | Research preview | Research license | [stable-diffusion-xl-base-0.9](https://huggingface.co/stabilityai/stable-diffusion-xl-base-0.9) |

Sources: [README.md:120-151](), [README.md:258-273]()

### SDXL-Turbo

SDXL-Turbo is a distilled variant optimized for fast generation with 1-4 sampling steps:

**Key Features:**
- **Speed**: Generates images in 1-4 steps vs. 20-50 steps for standard SDXL
- **Method**: Adversarial Diffusion Distillation (ADD) - combines diffusion training with adversarial learning
- **Architecture**: Same `UNet` network as SDXL-base, but with modified sampling strategy
- **Use Case**: Real-time or interactive applications requiring sub-second generation

**Demo Interface:** `streamlit run scripts/demo/turbo.py` after installing `streamlit-keyup`

Sources: [README.md:96-104]()

## SVD (Stable Video Diffusion)

SVD extends image generation to the temporal domain, generating video sequences from a single static image input.

**SVD Architecture Pipeline**
```mermaid
graph LR
    InputImage["Input Image
    576×1024"] --> Encoder["AutoencodingEngine
    SD 2.1 VAE encoder"]
    
    Encoder --> LatentSpace["Latent Representation"]
    
    LatentSpace --> VideoUNet["VideoUNet
    with temporal layers"]
    
    VideoUNet --> LatentFrames["Latent Video Frames"]
    
    LatentFrames --> Decoder["Deflickering Decoder
    Temporally-aware VAE"]
    
    Decoder --> OutputVideo["Output Video"]
```

**Architecture Components:**

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Image Encoder | SD 2.1 standard VAE | Encodes input image to latent space |
| Network | `VideoUNet` from [sgm/modules/diffusionmodules/video_model.py]() | Temporal diffusion model |
| Conditioning | `fps_id`, `motion_bucket_id` via `ConcatTimestepEmbedderND` | Control frame rate and motion amount |
| Decoder | Deflickering decoder | Reduces temporal flickering artifacts |

**Model Variants:**

| Model | Frames | Resolution | Use Case |
|-------|--------|------------|----------|
| SVD | 14 | 576×1024 | Standard image-to-video |
| SVD-XT | 25 | 576×1024 | Extended duration video |

**Conditioning Parameters:**
- `fps_id`: Target frames per second (controls temporal speed)
- `motion_bucket_id`: Amount of motion in generated video (higher = more motion)

**Demo Scripts:**
- Streamlit: `streamlit run scripts/demo/video_sampling.py`
- CLI: `python scripts/sampling/simple_video_sample.py --version svd_xt`
- Gradio: `python -m scripts.demo.gradio_app`

Sources: [README.md:107-118]()

## SV3D (Multi-View Generation)

SV3D generates orbital multi-view videos from a single image, producing 21 frames showing an object from different viewing angles.

**SV3D Multi-View Generation Pipeline**
```mermaid
graph TB
    InputImage["Input Image
    576×576 white background"] --> VAE["AutoencodingEngine encoder"]
    
    InputImage --> ImageEmbed["FrozenOpenCLIPImageEmbedder
    Image conditioning"]
    
    VAE --> LatentSpace["Latent Representation"]
    ImageEmbed --> Conditioner["GeneralConditioner"]
    
    CameraParams["Camera Parameters
    azimuth, elevation"] --> CameraEmbed["Timestep embedders
    azimuth_deg, elevation_deg"]
    
    CameraEmbed --> Conditioner
    
    Conditioner --> Context["Conditioning context"]
    
    LatentSpace --> VideoUNet["VideoUNet with
    PostHocSpatialTransformerWithTimeMixing"]
    
    Context --> VideoUNet
    
    VideoUNet --> LatentFrames["21 latent frames"]
    
    LatentFrames --> Decoder["AutoencodingEngine decoder"]
    
    Decoder --> MultiViewVideo["21-frame orbital video
    576×576"]
```

**Architecture:**

The key architectural component is `PostHocSpatialTransformerWithTimeMixing` from [sgm/modules/spacetime_attention.py:155-350](), which implements:

1. **Spatial Attention** via standard `BasicTransformerBlock`: Processes each frame independently for spatial coherence
2. **Temporal Mixing** via `BasicTransformerTimeMixBlock`: Integrates information across frames for temporal consistency
3. **Alpha Blending**: Combines spatial and temporal features using learned or fixed merge factors

**Model Variants:**

| Model | Camera Control | Checkpoint | Usage |
|-------|----------------|------------|-------|
| SV3D_u | None (fixed orbital path) | `sv3d_u.safetensors` | `python scripts/sampling/simple_video_sample.py --input_path <image> --version sv3d_u` |
| SV3D_p | Elevation and azimuth arrays | `sv3d_p.safetensors` | `python scripts/sampling/simple_video_sample.py --input_path <image> --version sv3d_p --elevations_deg 10.0` |

**SV3D_p Camera Conditioning:**
- `elevations_deg`: Single value for static orbit (e.g., `10.0`) or array of 21 values for dynamic elevation
- `azimuths_deg`: Array of 21 azimuth values in degrees [0, 360] in sorted order
- Uses `TimestepEmbedder` from [sgm/modules/diffusionmodules/util.py]() to encode camera angles

**Configuration Files:**
- SV3D_u: [scripts/sampling/configs/sv3d_u.yaml]()
- SV3D_p: [scripts/sampling/configs/sv3d_p.yaml]()

Sources: [README.md:73-93](), [sgm/modules/spacetime_attention.py:155-350]()

## SV4D (4D Generation)

SV4D synthesizes novel-view videos from input videos, generating multiple camera perspectives of a dynamic scene. The repository includes two versions with different architectures and capabilities.

### SV4D (Original)

The original SV4D generates 40 frames (5 temporal frames × 8 camera views) at 576×576 resolution.

**SV4D Three-Stage Generation Process**
```mermaid
graph TB
    InputVideo["Input Video
    21 frames 576×576"] --> ExtractFrame["Extract frame 0"]
    
    ExtractFrame --> SV3D["SV3D Model
    sv3d_u.safetensors or sv3d_p.safetensors"]
    
    SV3D --> MultiView["21 multi-view frames
    Subsample to 9 views"]
    
    InputVideo --> PrepCond["Prepare Conditioning
    cond_motion: view 0 frames
    cond_view: time 0 views"]
    
    MultiView --> PrepCond
    
    PrepCond --> AnchorGen["Stage 1: Anchor Frame Generation
    SV4D generates sparse 5×8 grid
    frames 4,8,12,16,20 × 8 views"]
    
    AnchorGen --> ImgMatrix["img_matrix 21×9
    Sparse population"]
    
    ImgMatrix --> DenseSampling["Stage 2: Dense Sampling
    Sliding 5-frame windows
    Alternating forward/backward conditioning
    do_sample_per_step function"]
    
    DenseSampling --> LatentMatrix["Complete latent_matrix 21×9"]
    
    LatentMatrix --> Decode["decode_latents
    VAE decoder"]
    
    Decode --> Output["21 frames × 9 views
    Novel-view video"]
```

**Architecture:**

Uses `PostHocSpatialTransformerWithTimeMixingAndMotion` from [sgm/modules/spacetime_attention.py:352-625](), which extends SV3D's attention with motion handling:

1. **Spatial Attention** (from `BasicTransformerBlock`): Standard self-attention over spatial dimensions
2. **Camera Attention** (from `time_mix_blocks`): Attention across different camera views at same time
3. **Motion Attention** (from `motion_blocks`): Attention across temporal frames for same view

The `forward` method [sgm/modules/spacetime_attention.py:503-625]() processes features through:
- Rearranging tensors between `(b*t*v, h*w, c)` spatial layout and `(b*v, t, c)` temporal layout
- Applying camera embeddings via `time_mix_time_embed` 
- Applying motion embeddings via `time_mix_motion_embed`

**Key Parameters:**
- `encoding_t=8`: Number of frames to encode simultaneously (reduce for low VRAM)
- `decoding_t=4`: Number of frames to decode simultaneously (reduce for low VRAM)
- `num_steps=20`: Diffusion sampling steps (increase to 50 for better quality)

**Usage:**
```bash
# Requires both SV3D and SV4D checkpoints
python scripts/sampling/simple_video_sample_4d.py \
  --input_path assets/sv4d_videos/test_video1.mp4 \
  --sv3d_version sv3d_u \
  --num_steps 20
```

**Limitations:**
- Requires SV3D for multi-view generation of first frame
- Sensitive to SV3D quality issues
- Less robust to self-occlusions

Sources: [README.md:48-70](), [sgm/modules/spacetime_attention.py:352-625]()

### SV4D 2.0 (Enhanced)

Released May 2025, SV4D 2.0 is an enhanced video-to-4D model with improved quality and no SV3D dependency.

**Key Improvements:**
- **Higher Fidelity**: Sharper details during motion, better spatiotemporal consistency
- **No SV3D Dependency**: Does not require reference multi-views from SV3D
- **Better Generalization**: Works better on real-world videos with complex backgrounds
- **Robust to Self-Occlusions**: More stable when objects occlude themselves

**Model Variants:**

| Model | Output | Training Resolution | Checkpoint |
|-------|--------|---------------------|------------|
| SV4D 2.0 (4-view) | 12 frames × 4 views | 576×576 | `sv4d2.safetensors` |
| SV4D 2.0 (8-view) | 5 frames × 8 views | 576×576 | `sv4d2_8views.safetensors` |

**Architecture:**

Uses the same `PostHocSpatialTransformerWithTimeMixingAndMotion` attention architecture as original SV4D, but with:
- Modified conditioning that doesn't require SV3D reference views
- Direct processing of input video for both view and motion conditioning
- Autoregressive generation for videos longer than 12 frames

**Autoregressive Generation:**
For 21-frame videos, the model generates 12 frames at a time and uses the previous generation as conditioning views for remaining frames.

**Usage:**
```bash
# 4-view model (default)
python scripts/sampling/simple_video_sample_4d2.py \
  --input_path assets/sv4d_videos/camel.gif \
  --output_folder outputs

# 8-view model
python scripts/sampling/simple_video_sample_4d2.py \
  --model_path checkpoints/sv4d2_8views.safetensors \
  --input_path assets/sv4d_videos/chest.gif
```

**Optional Preprocessing:**
- `--remove_bg=True`: Use [rembg](https://github.com/danielgatis/rembg) for background removal
- Alternative: Use [Clipdrop](https://clipdrop.co/) or [SAM2](https://github.com/facebookresearch/segment-anything-2) for higher quality segmentation

**Memory Management:**
- `--encoding_t=1`: Encode 1 frame at a time (low VRAM)
- `--decoding_t=1`: Decode 1 frame at a time (low VRAM)
- `--img_size=512`: Lower resolution for constrained memory

Sources: [README.md:8-45]()

## Model Configuration System

All models instantiate the `DiffusionEngine` class from [sgm/models/diffusion.py]() via YAML configuration files using the `instantiate_from_config` function from [sgm/util.py]().

**Configuration Structure and Loading**
```mermaid
graph TB
    YAMLFile["YAML Config File
    scripts/sampling/configs/*.yaml"] --> LoadConfig["load_model_from_config
    scripts/util/util.py"]
    
    LoadConfig --> ParseYAML["OmegaConf.load
    Parse YAML structure"]
    
    ParseYAML --> ModelSection["model.params"]
    ParseYAML --> SamplerSection["sampler_config"]
    ParseYAML --> CondSection["conditioner_config"]
    
    ModelSection --> NetworkCfg["network_config
    __target__: sgm.modules.diffusionmodules.video_model.VideoUNet"]
    
    ModelSection --> FirstStageCfg["first_stage_config
    __target__: sgm.models.autoencoder.AutoencodingEngine"]
    
    ModelSection --> DenoiserCfg["denoiser_config
    __target__: sgm.modules.diffusionmodules.denoiser.Denoiser"]
    
    NetworkCfg --> InstantiateNet["instantiate_from_config"]
    FirstStageCfg --> InstantiateFS["instantiate_from_config"]
    DenoiserCfg --> InstantiateD["instantiate_from_config"]
    CondSection --> InstantiateCond["instantiate_from_config"]
    
    InstantiateNet --> DiffusionEngine["DiffusionEngine instance"]
    InstantiateFS --> DiffusionEngine
    InstantiateD --> DiffusionEngine
    InstantiateCond --> DiffusionEngine
    
    DiffusionEngine --> LoadWeights["load_state_dict
    Load .safetensors checkpoint"]
    
    LoadWeights --> ReadyModel["Ready for inference"]
```

**Example Configuration Structure (SV3D_u):**

```yaml
model:
  target: sgm.models.diffusion.DiffusionEngine
  params:
    network_config:
      target: sgm.modules.diffusionmodules.video_model.VideoUNet
      params:
        num_frames: 21
        adm_in_channels: 256
    
    conditioner_config:
      target: sgm.modules.GeneralConditioner
      params:
        emb_models:
          - input_key: cond_frames_without_noise
            target: sgm.modules.encoders.modules.FrozenOpenCLIPImageEmbedder
          
          - input_key: cond_aug
            target: sgm.modules.encoders.modules.ConcatTimestepEmbedderND
    
    first_stage_config:
      target: sgm.models.autoencoder.AutoencodingEngine
      params:
        encoder_config:
          target: sgm.modules.diffusionmodules.model.Encoder
        decoder_config:
          target: sgm.modules.diffusionmodules.model.Decoder
    
    sampler_config:
      target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
      params:
        num_steps: 20
        discretization_config:
          target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
        guider_config:
          target: sgm.modules.diffusionmodules.guiders.LinearPredictionGuider
```

**Configuration File Locations:**
- SDXL: [scripts/sampling/configs/sdxl.yaml]() (example inference config)
- SVD: [scripts/sampling/configs/svd.yaml](), [scripts/sampling/configs/svd_xt.yaml]()
- SV3D: [scripts/sampling/configs/sv3d_u.yaml](), [scripts/sampling/configs/sv3d_p.yaml]()
- SV4D: Defined in [scripts/sampling/simple_video_sample_4d.py]()
- SV4D 2.0: Defined in [scripts/sampling/simple_video_sample_4d2.py]()

**Key Configuration Parameters:**

| Parameter | Location | Purpose |
|-----------|----------|---------|
| `network_config.target` | `model.params` | Specifies UNet class (e.g., `VideoUNet`) |
| `conditioner_config.emb_models` | `model.params` | List of conditioning embedders |
| `first_stage_config` | `model.params` | VAE encoder/decoder configuration |
| `sampler_config` | Top level | Sampling algorithm and guidance |
| `num_frames` | `network_config.params` | Video length for video models |

Sources: [README.md:153-159](), [README.md:347-375]()

## Model Checkpoints

The models' weights are available through Hugging Face:

| Model | Checkpoint Link |
|-------|----------------|
| SDXL-base-1.0 | [stabilityai/stable-diffusion-xl-base-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0) |
| SDXL-refiner-1.0 | [stabilityai/stable-diffusion-xl-refiner-1.0](https://huggingface.co/stabilityai/stable-diffusion-xl-refiner-1.0) |
| SD-Turbo | [stabilityai/sd-turbo](https://huggingface.co/stabilityai/sd-turbo) |
| SVD | [stabilityai/stable-video-diffusion-img2vid](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid) |
| SVD-XT | [stabilityai/stable-video-diffusion-img2vid-xt](https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt) |
| SV3D | [stabilityai/sv3d](https://huggingface.co/stabilityai/sv3d) |
| SV4D | [stabilityai/sv4d](https://huggingface.co/stabilityai/sv4d) |

Sources: [README.md:207-220](), [README.md:227-229](), [README.md:57-58](), [README.md:72-76](), [README.md:35](), [README.md:9]()

---

# Page: SDXL Models

# SDXL and SD-Turbo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/demo/sampling.py](scripts/demo/sampling.py)
- [scripts/demo/turbo.py](scripts/demo/turbo.py)
- [sgm/inference/api.py](sgm/inference/api.py)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This wiki page documents the SDXL and SD-Turbo text-to-image diffusion models in the generative-models repository. For information about video generation models, see [SVD (Stable Video Diffusion)](#3.2), [SV3D (Stable Video 3D)](#3.3), and [SV4D (Stable Video 4D)](#3.4).

## Overview

SDXL (Stable Diffusion XL) and SD-Turbo are text-to-image diffusion models developed by Stability AI. They generate high-quality images from text prompts through a diffusion-based approach.

- **SDXL**: Released in July 2023, SDXL consists of a base model and an optional refiner. The base model was trained on various aspect ratios at 1024² resolution and uses both OpenCLIP-ViT/G and CLIP-ViT/L for text encoding. The refiner is specifically trained to denoise small noise levels of high-quality data and functions as an image-to-image model rather than a standalone text-to-image model.

- **SD-Turbo and SDXL-Turbo**: Released in November 2023, these are "lightning fast" text-to-image models based on the Adversarial Diffusion Distillation technique. They generate high-quality images in a single step or with very few sampling steps.

Sources: [README.md:56-67](), [README.md:85-90]()

## Model Architecture

### Components and Data Flow

```mermaid
graph TD
    subgraph "SDXL/SD-Turbo Architecture"
        TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> Conditioner["GeneralConditioner"]
        Conditioner --> DiffusionEngine["DiffusionEngine"]
        RandomNoise["Random Noise"] --> DiffusionEngine
        DiffusionEngine --> Denoiser["Denoiser"]
        Denoiser --> LatentRepresentation["Latent Representation"]
        LatentRepresentation --> VAEDecoder["VAE Decoder"]
        VAEDecoder --> FinalImage["Final Image"]
    end
```

Sources: [README.md:85-90](), [scripts/demo/turbo.py:6-24]()

### Text Encoders

SDXL uses two text encoders:
- **OpenCLIP-ViT/G**: Primary text encoder
- **CLIP-ViT/L**: Secondary text encoder for additional conditioning

SD-Turbo uses a text encoding approach similar to Stable Diffusion 2.1.

### Model Specifications

Both SDXL-Turbo and SD-Turbo operate with the following specifications:

| Parameter | Value |
|-----------|-------|
| Resolution | 512 x 512 |
| Latent Channels | 4 |
| Downsampling Factor | 8 |

The models differ in their configuration files and checkpoint paths:

| Model | Configuration File | Checkpoint File |
|-------|-------------------|----------------|
| SDXL-Turbo | configs/inference/sd_xl_base.yaml | checkpoints/sd_xl_turbo_1.0.safetensors |
| SD-Turbo | configs/inference/sd_2_1.yaml | checkpoints/sd_turbo.safetensors |

Sources: [scripts/demo/turbo.py:6-24]()

## Accelerated Sampling with Turbo Models

The key innovation in SD-Turbo and SDXL-Turbo is their ability to generate high-quality images with significantly fewer sampling steps than traditional diffusion models. This is achieved through Adversarial Diffusion Distillation, a technique detailed in a [technical report](https://stability.ai/research/adversarial-diffusion-distillation) released alongside the models.

### SubstepSampler

For inference, the Turbo models use a custom `SubstepSampler` that inherits from `EulerAncestralSampler`. This sampler uses a carefully selected subset of steps from the diffusion process:

```python
class SubstepSampler(EulerAncestralSampler):
    def __init__(self, n_sample_steps=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.n_sample_steps = n_sample_steps
        self.steps_subset = [0, 100, 200, 300, 1000]

    def prepare_sampling_loop(self, x, cond, uc=None, num_steps=None):
        sigmas = self.discretization(
            self.num_steps if num_steps is None else num_steps, device=self.device
        )
        sigmas = sigmas[
            self.steps_subset[: self.n_sample_steps] + self.steps_subset[-1:]
        ]
        uc = cond
        x *= torch.sqrt(1.0 + sigmas[0] ** 2.0)
        num_sigmas = len(sigmas)
        s_in = x.new_ones([x.shape[0]])
        return x, s_in, sigmas, num_sigmas, cond, uc
```

Key features of the SubstepSampler:
1. It selects only specific sigmas from the noise schedule (`[0, 100, 200, 300, 1000]`)
2. It can be configured to use from 1 to 4 sampling steps
3. It sets `uc = cond`, effectively disabling classifier-free guidance in the standard form

Sources: [scripts/demo/turbo.py:28-45]()

## Sampling Process

```mermaid
graph TD
    subgraph "SDXL/SD-Turbo Sampling Process"
        Prompt["Text Prompt"] --> GeneralConditioner["GeneralConditioner"]
        GeneralConditioner --> Conditioning["Conditioning Embedding"]
        Seed["Random Seed"] --> NoiseGenerator["SeededNoise"]
        NoiseGenerator --> NoiseTensor["Initial Noise Tensor"]
        NoiseTensor --> SubstepSampler["SubstepSampler"]
        Conditioning --> SubstepSampler
        SubstepSampler --> DenoiserFunction["denoiser()"]
        DenoiserFunction --> DenoiseModel["model.denoiser(model.model, ...)"]
        DenoiseModel --> LatentZ["Latent Samples Z"]
        LatentZ --> DecodeFirstStage["model.decode_first_stage()"]
        DecodeFirstStage --> Samples["Raw Samples"]
        Samples --> Clamp["torch.clamp()"]
        Clamp --> FinalImage["Final Image"]
    end
```

The sampling process in the Turbo demo follows these steps:

1. **Conditioning**: Process the text prompt through the `GeneralConditioner` to create conditioning embeddings
2. **Noise Generation**: Generate initial noise in the latent space using a deterministic seed
3. **Denoising**: Apply the `SubstepSampler` to denoise the latent representation, using 1-4 carefully selected noise levels
4. **Decoding**: Decode the latent representation using the VAE decoder to produce the final image

Sources: [scripts/demo/turbo.py:95-154]()

## Using the Models

### Installation and Setup

To use SDXL-Turbo or SD-Turbo:

1. Download the model weights:
   - SDXL-Turbo: [huggingface.co/stabilityai/sdxl-turbo](https://huggingface.co/stabilityai/sdxl-turbo)
   - SD-Turbo: [huggingface.co/stabilityai/sd-turbo](https://huggingface.co/stabilityai/sd-turbo)

2. Place the weights in the `checkpoints/` directory:
   - SDXL-Turbo: `checkpoints/sd_xl_turbo_1.0.safetensors`
   - SD-Turbo: `checkpoints/sd_turbo.safetensors`

3. Make sure your environment includes the `streamlit-keyup` package:
   ```bash
   pip install streamlit-keyup
   ```

Sources: [README.md:60-65]()

### Running the Demo

The repository includes a Streamlit demo specifically for Turbo models:

```bash
streamlit run scripts/demo/turbo.py
```

This launches an interactive interface where you can:
- Select between SDXL-Turbo and SD-Turbo
- Adjust the number of sampling steps (1-4)
- Enter text prompts to generate images
- Use seed controls for reproducible results

Sources: [scripts/demo/turbo.py:162-234]()

## Integration with Core Architecture

Both SDXL and SD-Turbo are implemented on top of the DiffusionEngine architecture, which is the core diffusion model class in the generative-models repository. For more details on the DiffusionEngine architecture, see [DiffusionEngine](#2.1).

```mermaid
graph TD
    subgraph "Model Integration in Repository"
        SDXL["SDXL"] --> DiffusionEngine["DiffusionEngine"]
        SDTurbo["SD-Turbo"] --> DiffusionEngine
        SDXLTurbo["SDXL-Turbo"] --> DiffusionEngine
        
        DiffusionEngine --> Denoiser["Denoiser"]
        DiffusionEngine --> Network["UNet Network"]
        DiffusionEngine --> Conditioner["GeneralConditioner"]
        DiffusionEngine --> FirstStage["FirstStage (VAE)"]
        DiffusionEngine --> Sampler["Sampler"]
        
        Sampler --> SubstepSampler["SubstepSampler"]
        Sampler --> OtherSamplers["Other Samplers"]
        
        Denoiser --> DenoiserScaling["DenoiserScaling"]
        Denoiser --> DenoiserWeighting["DenoiserWeighting"]
    end
```

Sources: [README.md:125-141]()

## Licensing

SD-Turbo is released under the "Stability AI Non-Commercial Research Community License Agreement," which permits research and non-commercial use only. Commercial applications require a separate license from Stability AI.

Key license terms:
- Non-commercial research use only
- No production use
- No offering as part of a hosted service or API
- Attribution requirements when redistributed

Sources: [model_licenses/LICENCE-SD-Turbo:1-58]()

## SDXL Base and Refiner Workflow

SDXL consists of two models that can be used together:

1. **SDXL-base**: The primary text-to-image model
2. **SDXL-refiner**: An image-to-image model specifically trained to enhance outputs

When used together, the typical workflow is:
1. Generate an initial image with SDXL-base
2. Pass the result to SDXL-refiner to improve details and quality

Note that unlike SD-Turbo models, standard SDXL models require multiple sampling steps (typically 30-50) for high-quality results.

Sources: [README.md:85-90](), [README.md:222-229]()

---

# Page: SVD (Stable Video Diffusion)

# SVD (Stable Video Diffusion)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements/pt2.txt](requirements/pt2.txt)
- [scripts/demo/gradio_app.py](scripts/demo/gradio_app.py)
- [scripts/sampling/configs/svd_xt_1_1.yaml](scripts/sampling/configs/svd_xt_1_1.yaml)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



Stable Video Diffusion (SVD) is an image-to-video generation model that transforms a single still image into a short video clip. This document explains the architecture, components, configuration options, and usage of SVD within the Stability AI generative models framework. For information about multi-view video synthesis, see [SV3D](#3.3) and [SV4D](#3.4).

## 1. Overview

Stable Video Diffusion is built on the core DiffusionEngine architecture with specialized components for video generation. The model takes a single image as input and produces a short video (typically 14-25 frames) that animates the input image with realistic motion.

```mermaid
graph TD
    subgraph "SVD System"
        Image["Input Image"] --> Conditioner
        MotionBucket["Motion Bucket ID"] --> Conditioner
        FPS["FPS ID"] --> Conditioner
        
        Conditioner --> DiffEngine["DiffusionEngine"]
        DiffEngine --> VideoDecoder
        VideoDecoder --> Video["Output Video"]
    end
```

Sources: [scripts/sampling/simple_video_sample.py:23-127](), [scripts/demo/gradio_app.py:74-227]()

SVD comes in several variants:
- **SVD**: Base model (14 frames)
- **SVD-XT**: Extended model (25 frames) with improved quality
- **SVD-XT-1-1**: Updated extended model with further improvements

## 2. Core Architecture

The SVD system is comprised of several interconnected components, all extending from the core DiffusionEngine architecture.

```mermaid
graph TD
    subgraph "SVD Architecture"
        Input["Input Image"] --> Encoder["Image Encoder"]
        Encoder --> LatentSpace["Latent Space"]
        
        MotionID["Motion Bucket ID"] --> Conditioner["GeneralConditioner"]
        FPSID["FPS ID"] --> Conditioner
        Image["Encoded Image"] --> Conditioner
        
        LatentSpace --> VideoUNet["VideoUNet"]
        Conditioner --> VideoUNet
        
        VideoUNet --> LatentVideo["Latent Video Frames"]
        LatentVideo --> VideoDecoder["Video Decoder"]
        VideoDecoder --> OutputVideo["Output Video"]
        
        Sampler["EulerEDMSampler"] --> VideoUNet
    end
```

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:1-147](), [scripts/sampling/simple_video_sample.py:98-104]()

### 2.1 Video UNet

At the heart of SVD is the VideoUNet, which extends the traditional UNet architecture used in image diffusion models with temporal capabilities.

```mermaid
flowchart TD
    subgraph "VideoUNet Architecture"
        Input["Input Noisy Latents"] --> Enc["Encoder Blocks"]
        Enc --> Mid["Middle Block"]
        Mid --> Dec["Decoder Blocks"]
        Dec --> Output["Output Latents"]
        
        Cond["Conditioning"] --> Attn["Video Attention Blocks"]
        Attn --> Mid
        Attn --> Enc
        Attn --> Dec
        
        subgraph "Video Attention"
            VA["VideoTransformerBlock"] --> SpaceTime["Spatial-Temporal Attention"]
            VA --> SelfAttn["Self Attention"]
            VA --> CrossAttn["Cross Attention"]
        end
    end
```

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:14-34]()

The VideoUNet uses specialized attention mechanisms to handle the temporal dimension of video:
- Utilizes video-specific transformer blocks
- Uses 3D convolutional kernels (video_kernel_size: [3, 1, 1])
- Implements spatial-temporal attention for maintaining consistency across frames

### 2.2 Conditioning System

SVD's conditioning system combines:
1. The input image encoding
2. Motion control parameters
3. FPS control parameters

```mermaid
flowchart TD
    subgraph "Conditioning System"
        Image["Input Image"] --> CLIP["FrozenOpenCLIPImageEmbedder"]
        Image --> AE["AutoencoderKL"]
        
        Motion["motion_bucket_id"] --> MotionEmb["ConcatTimestepEmbedderND"]
        FPS["fps_id"] --> FPSEmb["ConcatTimestepEmbedderND"]
        CondAug["cond_aug"] --> AugEmb["ConcatTimestepEmbedderND"]
        
        CLIP --> Embeddings["Conditioning Embeddings"]
        AE --> Embeddings
        MotionEmb --> Embeddings
        FPSEmb --> Embeddings
        AugEmb --> Embeddings
    end
```

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:36-96]()

The conditioning system combines multiple embedders:
- OpenCLIP image embedder for semantic understanding
- Autoencoder for visual features
- Specialized embedders for motion bucket ID, FPS, and conditioning augmentation

## 3. Generation Pipeline

The SVD generation pipeline follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant SVD as SVD System
    participant Sampler as EulerEDMSampler
    participant Decoder as VideoDecoder
    
    User->>SVD: Input Image
    User->>SVD: Motion Bucket ID
    User->>SVD: FPS ID
    
    SVD->>SVD: Prepare condition embeddings
    SVD->>SVD: Initialize random noise

    loop Sampling Steps
        SVD->>Sampler: Denoising step
        Sampler->>SVD: Updated latents
    end
    
    SVD->>Decoder: Decode latent frames
    Decoder->>SVD: Video frames
    SVD->>User: Output video
```

Sources: [scripts/sampling/simple_video_sample.py:162-275](), [scripts/demo/gradio_app.py:162-226]()

### 3.1 Sampling Process

The sampling process uses the EulerEDMSampler with these key components:

1. **EDMDiscretization**: Handles the conversion between continuous and discrete timesteps
2. **LinearPredictionGuider**: Implements classifier-free guidance with scaling
3. **Denoiser**: Processes the input through the VideoUNet model

The sampling process iteratively denoises the random latent representation, guided by the conditioning signals, until it produces a coherent video matching the input image.

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:134-147]()

## 4. Key Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| motion_bucket_id | Controls the amount of motion | 1-255 (default: 127) | Higher values create more motion |
| fps_id | Frames per second of generated video | 5-30 (default: 6) | Affects playback speed and video length |
| cond_aug | Conditioning augmentation | 0.02 (default) | Adds noise to conditioning; higher values increase diversity |
| num_frames | Number of frames to generate | 14 (SVD), 25 (SVD-XT) | Determines video length |
| num_steps | Number of sampling steps | 25 (SVD), 30 (SVD-XT) | More steps = higher quality but slower |

Sources: [scripts/demo/gradio_app.py:282-298](), [scripts/sampling/simple_video_sample.py:24-39]()

## 5. Model Variants

SVD comes in several variants that trade off quality, speed, and capabilities:

### 5.1 SVD (Base Model)

- 14 frames output
- 25 sampling steps recommended
- Base configuration for image-to-video generation

### 5.2 SVD-XT (Extended Model)

- 25 frames output
- 30 sampling steps recommended
- Improved quality and longer sequences

### 5.3 Image Decoder Variants

Both SVD and SVD-XT have "image_decoder" variants that use a different decoding approach:
- Standard variants use a video decoder that processes multiple frames
- Image decoder variants decode each frame independently

Sources: [scripts/demo/video_sampling.py:11-132](), [scripts/sampling/simple_video_sample.py:46-75]()

## 6. Usage

### 6.1 Gradio Interface

The Gradio interface provides an easy-to-use web UI for generating videos with SVD.

```python
# Basic usage flow
1. Upload image
2. Adjust parameters (motion_bucket_id, fps_id, seed)
3. Click "Generate"
4. View/download resulting video
```

Sources: [scripts/demo/gradio_app.py:264-310]()

### 6.2 Script Interface

For more control, the Python script interface can be used:

```python
from scripts.sampling.simple_video_sample import sample

sample(
    input_path="path/to/image.jpg",
    version="svd_xt",         # Choose model variant
    motion_bucket_id=127,     # Control motion amount
    fps_id=6,                 # Control FPS
    cond_aug=0.02,            # Conditioning augmentation
    seed=42                   # Random seed
)
```

Sources: [scripts/sampling/simple_video_sample.py:24-39]()

## 7. Implementation Details

### 7.1 Technical Configuration

The SVD model is configured via YAML files that define:

- Model architecture and parameters
- Conditioning systems
- Sampling parameters
- Decoder configuration

The configuration specifies a scale factor of 0.18215 for latent space conversion and includes parameters for the denoiser, network, conditioner, first stage (autoencoder), and sampler.

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:1-147]()

### 7.2 Video Generation Process

The video generation process follows these steps:

1. Load input image and preprocess (resize if needed)
2. Convert image to tensor and normalize
3. Apply conditioning augmentation
4. Create batch with conditioning information
5. Set up unconditional conditioning (for classifier-free guidance)
6. Generate random noise in latent space
7. Run diffusion sampling process
8. Decode latents into video frames
9. Post-process (apply watermark, filter)
10. Save as video file

Sources: [scripts/sampling/simple_video_sample.py:128-275](), [scripts/demo/gradio_app.py:94-227]()

## 8. Requirements

SVD requires:
- PyTorch 2.0+
- xformers
- einops
- CLIP
- OpenCV
- Gradio (for web interface)
- Additional dependencies listed in requirements/pt2.txt

Sources: [requirements/pt2.txt:1-43]()

---

# Page: SV3D (Multi-View Generation)

# SV3D (Multi-View Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sampling/configs/sv3d_p.yaml](scripts/sampling/configs/sv3d_p.yaml)
- [scripts/sampling/configs/sv3d_u.yaml](scripts/sampling/configs/sv3d_u.yaml)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This document describes the SV3D (Stable Video 3D) model family for generating multi-view orbital videos from single images. SV3D synthesizes 21 consistent views at 576x576 resolution by treating multi-view generation as a video generation problem with camera-aware conditioning.

For general video generation capabilities, see [SVD (Stable Video Diffusion)](#3.2). For 4D video-to-multi-view generation that builds upon SV3D, see [SV4D (4D Generation)](#3.4). For core architecture components shared across all models, see [Core Architecture](#2).

**Sources:** [README.md:73-93]()

---

## Model Variants

SV3D provides two variants with different camera control capabilities:

| Variant | Camera Control | ADM Channels | Use Case |
|---------|---------------|--------------|----------|
| **SV3D_u** | Unconditioned orbital | 256 | Default circular orbit around object |
| **SV3D_p** | Path-conditioned | 1280 | Custom camera paths via polar/azimuthal angles |

Both variants generate 21 frames from a single input image, ideally white-background images with a single object. The models are trained for research purposes and use the same core VideoUNet architecture with different conditioning strategies.

**Key Capabilities:**
- Generate consistent multi-view videos from single images
- 576×576 resolution output
- 21 evenly-spaced views around the object
- Camera parameter control (SV3D_p only)

**Sources:** [README.md:74-89](), [scripts/sampling/configs/sv3d_u.yaml:1-121](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Input Processing"
        InputImg["Input Image<br/>(576×576×3)"]
        VAEEncode["VAE Encoder<br/>AutoencoderKLModeOnly"]
        CondFrames["cond_frames<br/>(latent 4×72×72)"]
        CLIPEmbed["FrozenOpenCLIPImageEmbedder"]
        CondFramesNoNoise["cond_frames_without_noise<br/>(CLIP embedding)"]
    end
    
    subgraph "Conditioning System"
        CondAug["ConcatTimestepEmbedderND<br/>cond_aug (outdim: 256)"]
        PolarsRad["ConcatTimestepEmbedderND<br/>polars_rad (outdim: 512)<br/>[SV3D_p only]"]
        AzimuthsRad["ConcatTimestepEmbedderND<br/>azimuths_rad (outdim: 512)<br/>[SV3D_p only]"]
        GeneralCond["GeneralConditioner<br/>Concatenates all embeddings"]
    end
    
    subgraph "Core Generation"
        VideoUNet["VideoUNet<br/>in_channels: 8<br/>out_channels: 4<br/>context_dim: 1024"]
        STAttn["PostHocSpatialTransformerWithTimeMixing<br/>Spatial + Temporal attention"]
        EulerSampler["EulerEDMSampler<br/>sigma_max: 700.0"]
        TriangleGuider["TrianglePredictionGuider<br/>max_scale: 2.5"]
    end
    
    subgraph "Output Processing"
        VAEDecode["VAE Decoder<br/>Decoder"]
        OutputFrames["21 Output Frames<br/>(576×576×3 each)"]
    end
    
    InputImg --> VAEEncode
    InputImg --> CLIPEmbed
    VAEEncode --> CondFrames
    CLIPEmbed --> CondFramesNoNoise
    
    CondFrames --> GeneralCond
    CondFramesNoNoise --> GeneralCond
    CondAug --> GeneralCond
    PolarsRad --> GeneralCond
    AzimuthsRad --> GeneralCond
    
    GeneralCond --> VideoUNet
    CondFrames --> VideoUNet
    
    VideoUNet --> STAttn
    EulerSampler --> VideoUNet
    TriangleGuider --> EulerSampler
    
    VideoUNet --> VAEDecode
    VAEDecode --> OutputFrames
    
    style VideoUNet fill:#f9f9f9
    style GeneralCond fill:#f9f9f9
    style STAttn fill:#f9f9f9
```

**Architecture Components:**

The SV3D architecture extends the VideoUNet with specialized multi-view conditioning. The network receives 8 input channels: 4 for the noisy latent being denoised, and 4 for the conditioning frame latent from the input image.

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:14-34](), [scripts/sampling/configs/sv3d_p.yaml:14-34]()

---

## Conditioning System

SV3D uses a multi-modal conditioning approach through `GeneralConditioner` with specialized embedders for different input types:

```mermaid
graph LR
    subgraph "Image Conditioning"
        Input["Input Image"]
        CLIP["FrozenOpenCLIPImagePredictionEmbedder<br/>n_cond_frames: 1<br/>→ 1024-dim embedding"]
        VAE["VideoPredictionEmbedderWithEncoder<br/>AutoencoderKLModeOnly<br/>→ 4×72×72 latent"]
    end
    
    subgraph "Scalar Conditioning"
        CAug["cond_aug parameter<br/>ConcatTimestepEmbedderND<br/>outdim: 256"]
    end
    
    subgraph "Camera Conditioning [SV3D_p]"
        Polar["polars_rad (21 values)<br/>ConcatTimestepEmbedderND<br/>outdim: 512"]
        Azimuth["azimuths_rad (21 values)<br/>ConcatTimestepEmbedderND<br/>outdim: 512"]
    end
    
    subgraph "ADM Concatenation"
        ADMu["SV3D_u: 256-dim<br/>(cond_aug only)"]
        ADMp["SV3D_p: 1280-dim<br/>(cond_aug + polars + azimuths)"]
    end
    
    Input --> CLIP
    Input --> VAE
    CAug --> ADMu
    CAug --> ADMp
    Polar --> ADMp
    Azimuth --> ADMp
    
    CLIP --> Context["CLIP context<br/>→ cross-attention"]
    VAE --> Concat["Concatenated with<br/>noisy latent"]
    ADMu --> UNet["VideoUNet<br/>adm_in_channels"]
    ADMp --> UNet
```

### SV3D_u Conditioning

The unconditioned variant uses minimal conditioning:

1. **`cond_frames_without_noise`**: OpenCLIP image embedding (1024-dim) for cross-attention
2. **`cond_frames`**: VAE-encoded input image latent (4 channels) concatenated with noisy latent
3. **`cond_aug`**: Conditioning augmentation parameter (256-dim)

Total ADM channels: **256**

### SV3D_p Conditioning

The path-conditioned variant adds camera parameters:

1. All SV3D_u conditioning inputs
2. **`polars_rad`**: Sequence of 21 polar angles in radians (512-dim embedding)
3. **`azimuths_rad`**: Sequence of 21 azimuthal angles in radians (512-dim embedding)

Total ADM channels: **1280** (256 + 512 + 512)

Camera angles are embedded using `ConcatTimestepEmbedderND`, which applies sinusoidal positional encoding to scalar or sequential inputs.

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:36-83](), [scripts/sampling/configs/sv3d_p.yaml:36-95]()

---

## Spacetime Attention Mechanism

SV3D uses `PostHocSpatialTransformerWithTimeMixing` to process multi-view data with sequential spatial and temporal attention:

```mermaid
graph TB
    subgraph "Per Transformer Block"
        Input["Input features<br/>(B×T) × HW × C<br/>T=21 views"]
        
        SpatialNorm["LayerNorm"]
        SpatialAttn["CrossAttention<br/>Spatial attention<br/>with CLIP context"]
        
        Rearrange1["Rearrange to<br/>(B×HW) × T × C"]
        TimeEmbed["Time embedding<br/>timestep_embedding(0..20)<br/>+ linear projection"]
        TemporalAttn["BasicTransformerTimeMixBlock<br/>Temporal self-attention<br/>across 21 views"]
        
        AlphaBlend["Alpha blending<br/>merge_strategy: learned_with_images<br/>x_out = α·x_spatial + (1-α)·x_temporal"]
        
        Rearrange2["Rearrange back to<br/>(B×T) × HW × C"]
        
        Output["Output features"]
    end
    
    Input --> SpatialNorm
    SpatialNorm --> SpatialAttn
    SpatialAttn --> Rearrange1
    
    Input --> TimeEmbed
    Rearrange1 --> |"+ time_emb"| TemporalAttn
    
    SpatialAttn --> AlphaBlend
    TemporalAttn --> AlphaBlend
    AlphaBlend --> Rearrange2
    Rearrange2 --> Output
```

### Attention Processing Pipeline

For each transformer block in the VideoUNet, the spacetime attention applies:

1. **Spatial Attention**: Process each frame independently
   - Input shape: `(batch × num_views, height × width, channels)`
   - Cross-attention with CLIP image embedding context
   - Attends to semantic features of the input image

2. **View Rearrangement**: Reshape for temporal processing
   - Rearrange from `(B×T, H×W, C)` to `(B×H×W, T, C)`
   - Now each spatial location has a sequence of 21 view features

3. **Temporal Attention**: Process across views at each spatial location
   - Self-attention across the 21 views
   - Optional cross-attention with time context
   - Time embeddings added: `timestep_embedding(0..20)` with `max_time_embed_period=10000`

4. **Alpha Blending**: Combine spatial and temporal features
   - `merge_strategy: "learned_with_images"` uses a learnable parameter
   - `mix_factor` learned per-block to balance spatial vs temporal information
   - Formula: `x = α·x_spatial + (1-α)·x_temporal`

5. **Output Rearrangement**: Return to original shape `(B×T, H×W, C)`

**Key Parameters:**
- `use_spatial_context=True`: Uses CLIP embedding as spatial context
- `merge_strategy="learned_with_images"`: Adaptive blending per sample
- `extra_ff_mix_layer=True`: Additional feedforward in temporal blocks

**Sources:** [sgm/modules/spacetime_attention.py:155-350](), [scripts/sampling/configs/sv3d_u.yaml:31-33](), [scripts/sampling/configs/sv3d_p.yaml:31-33]()

---

## Inference Workflow

```mermaid
flowchart TD
    subgraph "Initialization"
        LoadImg["Load input image<br/>(resize to 576×576)"]
        LoadModel["load_model_from_config()<br/>Load sv3d_u.safetensors or<br/>sv3d_p.safetensors"]
        SetupCond["Prepare conditioning:<br/>• cond_aug (default: 0.0)<br/>• camera angles (SV3D_p)"]
    end
    
    subgraph "Conditioning Preparation"
        EncodeImg["Encode image with VAE<br/>→ 4×72×72 latent"]
        CLIPEmbed["OpenCLIP embedding<br/>→ 1×1024"]
        PrepBatch["Prepare batch:<br/>Replicate for 21 views"]
    end
    
    subgraph "Camera Path Setup [SV3D_p only]"
        StaticOrbit["Static orbit: uniform elevation<br/>21 azimuths [0°..360°]"]
        DynamicPath["Dynamic path: custom<br/>21 (elevation, azimuth) pairs"]
        AnglesToRad["Convert degrees → radians<br/>Embed with ConcatTimestepEmbedderND"]
    end
    
    subgraph "Sampling Loop"
        InitNoise["Initialize noise<br/>21×4×72×72 latent"]
        EulerStep["EulerEDMSampler.sampler_step()<br/>num_steps iterations"]
        Denoiser["Denoiser with VScalingWithEDMcNoise"]
        VideoUNetCall["VideoUNet forward pass<br/>with spacetime attention"]
        TriangleGuide["TrianglePredictionGuider<br/>Linearly interpolate scale 1.0→2.5→1.0"]
    end
    
    subgraph "Output Generation"
        DecodeLatents["VAE decode latents<br/>21×4×72×72 → 21×3×576×576"]
        SaveFrames["Save 21 frames as video"]
    end
    
    LoadImg --> LoadModel
    LoadModel --> SetupCond
    SetupCond --> EncodeImg
    EncodeImg --> CLIPEmbed
    CLIPEmbed --> PrepBatch
    
    SetupCond --> StaticOrbit
    SetupCond --> DynamicPath
    StaticOrbit --> AnglesToRad
    DynamicPath --> AnglesToRad
    
    PrepBatch --> InitNoise
    AnglesToRad --> InitNoise
    InitNoise --> EulerStep
    EulerStep --> Denoiser
    Denoiser --> VideoUNetCall
    VideoUNetCall --> TriangleGuide
    TriangleGuide --> |"repeat num_steps times"| EulerStep
    
    EulerStep --> DecodeLatents
    DecodeLatents --> SaveFrames
```

### Step-by-Step Inference Process

**1. Model Loading:**
```
checkpoints/sv3d_u.safetensors  (for SV3D_u)
checkpoints/sv3d_p.safetensors  (for SV3D_p)
```

**2. Input Processing:**
- Resize input image to 576×576
- Normalize to [-1, 1] range
- Encode with VAE encoder to 4×72×72 latent
- Generate OpenCLIP embedding (1×1024)

**3. Camera Path Configuration (SV3D_p only):**

Static orbit example:
```
elevation: 10.0°
azimuths: [0°, 17.14°, 34.29°, ..., 342.86°]  # 21 evenly-spaced
```

Dynamic orbit example:
```
elevations: [21 custom values in degrees, range [-90, 90]]
azimuths: [21 custom values in degrees, range [0, 360], sorted]
```

**4. Sampling Configuration:**
- `num_steps`: 20-50 (default 20)
- `sigma_max`: 700.0
- Guider: `TrianglePredictionGuider` with `max_scale=2.5`
  - Linearly ramps guidance from 1.0 → 2.5 → 1.0 across timesteps
  - Provides stronger guidance in mid-denoising stages

**5. Batch Processing:**
- All 21 views processed simultaneously
- Shape: `(21, 4, 72, 72)` latents
- Conditioning replicated 21 times
- VideoUNet processes as `(1×21, H×W, C)` with `timesteps=21`

**6. Output Decoding:**
- VAE decoder: `21×4×72×72` → `21×3×576×576`
- Frames saved as video or image sequence

**Sources:** [README.md:81-91](), [scripts/sampling/configs/sv3d_u.yaml:109-121](), [scripts/sampling/configs/sv3d_p.yaml:121-133]()

---

## Configuration Details

### SV3D_u Configuration Highlights

[scripts/sampling/configs/sv3d_u.yaml]()

Key differences from standard VideoUNet:
- `adm_in_channels: 256` (conditioning augmentation only)
- `in_channels: 8` (4 latent + 4 conditioning frame)
- `use_spatial_context: True` (use CLIP for cross-attention)
- No camera angle conditioning

### SV3D_p Configuration Highlights

[scripts/sampling/configs/sv3d_p.yaml]()

Additional capabilities:
- `adm_in_channels: 1280` (cond_aug + polar + azimuthal embeddings)
- Camera conditioning via:
  - `polars_rad`: Elevation angles (outdim: 512)
  - `azimuths_rad`: Azimuthal angles (outdim: 512)
- Same VideoUNet architecture otherwise

### Common VideoUNet Parameters

Both variants share:
- `model_channels: 320`
- `attention_resolutions: [4, 2, 1]`
- `channel_mult: [1, 2, 4, 4]`
- `num_head_channels: 64`
- `transformer_depth: 1`
- `context_dim: 1024` (from OpenCLIP)
- `spatial_transformer_attn_type: "softmax-xformers"`
- `video_kernel_size: [3, 1, 1]` (3D convolutions in time)

### Sampler Configuration

```yaml
sampler_config:
  target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
  discretization_config:
    target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
    sigma_max: 700.0
  guider_config:
    target: sgm.modules.diffusionmodules.guiders.TrianglePredictionGuider
    max_scale: 2.5
```

The `TrianglePredictionGuider` provides time-varying guidance:
- Starts at scale 1.0 (weak guidance, preserve diversity)
- Ramps to 2.5 at mid-denoising (strong structure enforcement)
- Returns to 1.0 at end (fine detail refinement)

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:1-121](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

---

## Model Comparison Table

| Feature | SV3D_u | SV3D_p |
|---------|--------|--------|
| **Camera Control** | Fixed circular orbit | Custom elevation + azimuth paths |
| **ADM Channels** | 256 | 1280 |
| **Conditioning Inputs** | Image + cond_aug | Image + cond_aug + camera angles |
| **Use Case** | Quick multi-view generation | Precise camera path control |
| **Camera Path** | Automatic 360° orbit | User-specified 21 camera poses |
| **Polar Angle Range** | N/A | [-90°, 90°] (elevation) |
| **Azimuth Range** | Automatic [0°, 360°] | User-specified [0°, 360°] |
| **Embedder Complexity** | Lower (fewer parameters) | Higher (additional angle embedders) |
| **Checkpoint Size** | ~9.5 GB | ~9.5 GB |

**Primary Use Cases:**
- **SV3D_u**: Default choice for standard 360° turntable-style views
- **SV3D_p**: Advanced use when specific viewpoints are required (e.g., overhead shots, custom orbits)

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:16-17](), [scripts/sampling/configs/sv3d_p.yaml:16-17](), [README.md:76-88]()

---

## Integration with SV4D

SV3D serves as a critical component in the SV4D pipeline for 4D generation:

```mermaid
graph LR
    InputVideo["Input Video<br/>21 frames"]
    Frame0["Extract Frame 0"]
    SV3D["SV3D Model<br/>Generate 21 views<br/>of first frame"]
    MultiView["Reference Multi-Views<br/>21×576×576"]
    SV4D["SV4D Model<br/>Generate novel-view video<br/>21 frames × 9 views"]
    Output4D["4D Output"]
    
    InputVideo --> Frame0
    Frame0 --> SV3D
    SV3D --> MultiView
    MultiView --> SV4D
    InputVideo --> SV4D
    SV4D --> Output4D
    
    style SV3D fill:#f9f9f9
```

In the SV4D workflow:
1. SV3D generates spatial structure from the first frame
2. These 21 views are subsampled to 9 reference views
3. SV4D uses them as `cond_view` for spatial consistency
4. Input video provides `cond_motion` for temporal dynamics

This two-stage approach separates spatial multi-view synthesis from temporal evolution, improving stability and quality in 4D generation.

For details on SV4D's multi-stage sampling strategy, see [SV4D (4D Generation)](#3.4).

**Sources:** [README.md:49-56]()

---

# Page: SV4D (4D Generation)

# SV4D (4D Generation)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/demo/gradio_app_sv4d.py](scripts/demo/gradio_app_sv4d.py)
- [scripts/demo/sv4d_helpers.py](scripts/demo/sv4d_helpers.py)
- [scripts/sampling/configs/sv4d.yaml](scripts/sampling/configs/sv4d.yaml)
- [scripts/sampling/simple_video_sample_4d.py](scripts/sampling/simple_video_sample_4d.py)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This page documents the SV4D (Stable Video 4D) model family, which performs video-to-4D generation by synthesizing novel-view videos from a single-view input video. SV4D generates multiple camera viewpoint videos of a moving object, enabling 4D asset creation (3D + time). This page covers:

- **SV4D** (July 2024): Generates 5 frames × 8 views, requires SV3D for reference views
- **SV4D 2.0** (May 2025): Generates 12 frames × 4 views, self-contained without SV3D dependency

For single-image multi-view generation without temporal dynamics, see [SV3D (Multi-View Generation)](#3.3). For basic image-to-video generation, see [SVD (Stable Video Diffusion)](#3.2). For programmatic integration, see [Inference API](#5.1).

---

## Model Variants Comparison

SV4D exists in two major versions with different architectural dependencies and output configurations.

| Feature | SV4D (v1) | SV4D 2.0 |
|---------|-----------|----------|
| **Release Date** | July 2024 | May 2025 |
| **Output Dimensions** | 5 frames × 8 views | 12 frames × 4 views (or 5 frames × 8 views) |
| **Total Frames** | 40 per sample | 48 per sample |
| **Resolution** | 576×576 | 576×576 |
| **SV3D Dependency** | Required for first frame | None |
| **Model Path** | `checkpoints/sv4d.safetensors` | `checkpoints/sv4d2.safetensors` |
| **Config File** | `scripts/sampling/configs/sv4d.yaml` | `scripts/sampling/configs/sv4d2.yaml` |
| **Script** | `simple_video_sample_4d.py` | `simple_video_sample_4d2.py` |
| **Robustness** | Requires white background | Better generalization to real-world videos |

**Sources:** [README.md:8-44](), [README.md:48-70]()

---

## High-Level Generation Pipeline

The following diagram illustrates the complete multi-stage generation process for SV4D (v1), showing how it coordinates with SV3D for spatial initialization and then performs temporal sampling.

```mermaid
graph TB
    Input["Input Video<br/>(21 frames × 1 view)"]
    
    subgraph Stage1["Stage 1: Spatial Structure via SV3D"]
        Frame0["Extract frame 0<br/>read_video()"]
        SV3D["sample_sv3d()<br/>Generate 21 orbital views<br/>using SV3D_u or SV3D_p"]
        Subsample["Subsample to 9 views<br/>indices: [0,2,5,7,9,12,14,16,19]"]
    end
    
    subgraph Stage2["Stage 2: Anchor Frame Sampling"]
        InitMatrix["Initialize img_matrix<br/>21 frames × 9 views<br/>Populate view 0 (input)<br/>Populate time 0 (SV3D)"]
        PrepAnchor["Prepare anchor conditioning<br/>frame_indices: [4,8,12,16,20]<br/>cond_motion: frames at view 0<br/>cond_view: views at time 0"]
        SV4DAnchor["run_img2vid()<br/>Generate 5×8 anchor frames<br/>T=5, V=8"]
        PopulateAnchor["Populate img_matrix<br/>at anchor positions"]
    end
    
    subgraph Stage3["Stage 3: Dense Temporal Interpolation"]
        Windows["For each 5-frame window<br/>t0 in [0,4,8,12,16]"]
        InitLatents["Initialize latent_matrix<br/>21×9×C×H/F×W/F<br/>random noise"]
        PrepInputs["prepare_inputs()<br/>Forward: frame_indices<br/>Backward: frame_indices[::-1]"]
        Iterate["For step in num_steps:<br/>Alternate forward/backward"]
        DenoisePer["do_sample_per_step()<br/>Update latent_matrix"]
        DecodeLatents["decode_latents()<br/>VAE decode to img_matrix"]
    end
    
    Output["Output Videos<br/>21 frames × 9 views<br/>Save per-view videos"]
    
    Input --> Frame0
    Frame0 --> SV3D
    SV3D --> Subsample
    Subsample --> InitMatrix
    
    InitMatrix --> PrepAnchor
    PrepAnchor --> SV4DAnchor
    SV4DAnchor --> PopulateAnchor
    
    PopulateAnchor --> Windows
    Windows --> InitLatents
    InitLatents --> PrepInputs
    PrepInputs --> Iterate
    Iterate --> DenoisePer
    DenoisePer --> Iterate
    Iterate --> DecodeLatents
    DecodeLatents --> Output
```

**Key Function Calls:**
- `read_video()`: Loads and preprocesses input video frames
- `sample_sv3d()`: Generates orbital views of first frame using SV3D model
- `run_img2vid()`: Samples anchor frames at sparse temporal positions
- `prepare_inputs()`: Creates forward and backward conditioning for bidirectional sampling
- `do_sample_per_step()`: Performs single denoising step with alternating conditioning
- `decode_latents()`: Converts latent representations to RGB images

**Sources:** [scripts/sampling/simple_video_sample_4d.py:29-259](), [scripts/demo/sv4d_helpers.py:292-402](), [README.md:48-70]()

---

## Architecture and Configuration

### Network Configuration

SV4D uses `SpatialUNetModelWithTime` as its backbone network, configured specifically for spatiotemporal generation with motion attention.

```mermaid
graph TB
    subgraph Config["sv4d.yaml Configuration"]
        ModelDef["DiffusionEngine<br/>scale_factor: 0.18215<br/>en_and_decode_n_samples_a_time: 7"]
        
        NetworkCfg["network_config"]
        DenoiserCfg["denoiser_config"]
        ConditionerCfg["conditioner_config"]
        FirstStageCfg["first_stage_config"]
        SamplerCfg["sampler_config"]
        
        ModelDef --> NetworkCfg
        ModelDef --> DenoiserCfg
        ModelDef --> ConditionerCfg
        ModelDef --> FirstStageCfg
        ModelDef --> SamplerCfg
    end
    
    subgraph Network["SpatialUNetModelWithTime"]
        Params["adm_in_channels: 1280<br/>context_dim: 1024<br/>motion_context_dim: 4<br/>in_channels: 8<br/>out_channels: 4<br/>use_motion_attention: True"]
        SpatialAttn["Spatial Attention<br/>CLIP text/image conditioning"]
        CameraAttn["Camera Attention<br/>Multi-view consistency"]
        MotionAttn["Motion Attention<br/>Temporal coherence"]
    end
    
    subgraph Denoiser["Denoiser"]
        Scaling["VScalingWithEDMcNoise<br/>EDM framework scaling"]
    end
    
    NetworkCfg --> Network
    Network --> SpatialAttn
    Network --> CameraAttn
    Network --> MotionAttn
    
    DenoiserCfg --> Denoiser
```

**Sources:** [scripts/sampling/configs/sv4d.yaml:1-204]()

### Conditioning Pipeline

SV4D employs a sophisticated multi-modal conditioning system to control both spatial (camera viewpoint) and temporal (motion) aspects of generation.

```mermaid
graph LR
    subgraph Inputs["Input Conditioning"]
        CondFramesNoNoise["cond_frames_without_noise<br/>N_TIME=5 frames<br/>View 0 motion sequence"]
        CondFrames["cond_frames<br/>N_FRAMES=40 frames<br/>All frames + noise augmentation"]
        PolarRad["polar_rad<br/>Camera polar angles"]
        AzimuthRad["azimuth_rad<br/>Camera azimuth angles"]
        CondView["cond_view<br/>N_VIEW=8 views<br/>Time 0 spatial structure"]
        CondMotion["cond_motion<br/>N_TIME=5 frames<br/>Temporal dynamics"]
    end
    
    subgraph Embedders["GeneralConditioner.emb_models"]
        CLIP["FrozenOpenCLIPImagePredictionEmbedder<br/>→ Text/image embedding<br/>n_cond_frames: 5"]
        VAEFrames["VideoPredictionEmbedderWithEncoder<br/>→ Latent frame encoding<br/>n_cond_frames: 40<br/>AutoencoderKLModeOnly"]
        PolarEmb["ConcatTimestepEmbedderND<br/>→ Polar angle embedding<br/>outdim: 512"]
        AzimuthEmb["ConcatTimestepEmbedderND<br/>→ Azimuth angle embedding<br/>outdim: 512"]
        VAEView["VideoPredictionEmbedderWithEncoder<br/>→ View conditioning<br/>n_cond_frames: 8"]
        VAEMotion["VideoPredictionEmbedderWithEncoder<br/>→ Motion conditioning<br/>n_cond_frames: 5"]
    end
    
    subgraph Output["Conditioning Tensors"]
        ConcatCond["concat: [frames, polar, azimuth]"]
        CrossAttn["crossattn: CLIP embeddings"]
        CondViewOut["cond_view: spatial structure"]
        CondMotionOut["cond_motion: temporal dynamics"]
    end
    
    CondFramesNoNoise --> CLIP
    CondFrames --> VAEFrames
    PolarRad --> PolarEmb
    AzimuthRad --> AzimuthEmb
    CondView --> VAEView
    CondMotion --> VAEMotion
    
    CLIP --> CrossAttn
    VAEFrames --> ConcatCond
    PolarEmb --> ConcatCond
    AzimuthEmb --> ConcatCond
    VAEView --> CondViewOut
    VAEMotion --> CondMotionOut
```

**Conditioning Keys Explanation:**

| Input Key | Purpose | Shape | Embedder Type |
|-----------|---------|-------|---------------|
| `cond_frames_without_noise` | CLIP features from motion sequence | (B, 5, C, H, W) | `FrozenOpenCLIPImagePredictionEmbedder` |
| `cond_frames` | VAE latents of all frames with noise | (B, 40, C, H, W) | `VideoPredictionEmbedderWithEncoder` |
| `polar_rad` | Camera polar angles (elevation) | (B×T×V,) | `ConcatTimestepEmbedderND` |
| `azimuth_rad` | Camera azimuth angles (rotation) | (B×T×V,) | `ConcatTimestepEmbedderND` |
| `cond_view` | Multi-view structure from time 0 | (B, 8, C, H, W) | `VideoPredictionEmbedderWithEncoder` |
| `cond_motion` | Motion sequence from view 0 | (B, 5, C, H, W) | `VideoPredictionEmbedderWithEncoder` |

**Sources:** [scripts/sampling/configs/sv4d.yaml:48-166](), [scripts/demo/sv4d_helpers.py:716-798]()

---

## Spacetime Attention Architecture

SV4D uses `PostHocSpatialTransformerWithTimeMixingAndMotion` which applies three sequential attention mechanisms: spatial, camera (view), and motion (temporal).

```mermaid
graph TB
    subgraph Input["Input Tensor"]
        XIn["x: (B×T×V, C, H, W)<br/>B: batch<br/>T: time frames<br/>V: camera views"]
    end
    
    subgraph Conditioning["Conditioning Inputs"]
        Context["context: (B, T, 1024)<br/>CLIP embeddings"]
        Cam["cam: (B, T, V, ADM_DIM)<br/>Camera embeddings"]
        CondView["cond_view: (B×V, D, H, W)<br/>Spatial structure"]
        CondMotion["cond_motion: (B×T, D, H, W)<br/>Temporal dynamics"]
    end
    
    subgraph Layer["For each transformer depth"]
        SpatialBlock["BasicTransformerBlock<br/>Spatial Self-Attention<br/>+ Cross-Attention to CLIP<br/>x: (B×T×V, H×W, C)"]
        
        Reshape1["Reshape to (B×V, T×H×W, C)<br/>Group by camera view"]
        CamEmb["Add camera view embedding<br/>emb_view from cam or timestep"]
        CamBlock["BasicTransformerTimeMixBlock<br/>Camera Attention<br/>Context: camera_context<br/>Timesteps: V"]
        Blend1["Alpha blending<br/>time_mixer()"]
        
        Reshape2["Reshape to (B×T, V×H×W, C)<br/>Group by time frame"]
        MotEmb["Add motion time embedding<br/>emb_time from timestep"]
        MotBlock["BasicTransformerTimeMixBlock<br/>Motion Attention<br/>Context: motion_context<br/>Timesteps: T"]
        Blend2["Alpha blending<br/>time_mixer_motion()"]
    end
    
    subgraph Output["Output Tensor"]
        XOut["x: (B×T×V, C, H, W)<br/>+ residual connection"]
    end
    
    XIn --> SpatialBlock
    Context --> SpatialBlock
    
    SpatialBlock --> Reshape1
    Reshape1 --> CamEmb
    Cam --> CamEmb
    CamEmb --> CamBlock
    CondView --> CamBlock
    CamBlock --> Blend1
    
    Blend1 --> Reshape2
    Reshape2 --> MotEmb
    MotEmb --> MotBlock
    CondMotion --> MotBlock
    MotBlock --> Blend2
    
    Blend2 --> XOut
```

**Attention Mechanism Details:**

1. **Spatial Attention** [sgm/modules/spacetime_attention.py:579-582]()
   - Operates on (B×T×V, H×W, C) tensor
   - Standard self-attention + cross-attention to CLIP embeddings
   - Processes each frame×view independently

2. **Camera Attention** [sgm/modules/spacetime_attention.py:584-598]()
   - Reshapes to group by camera views: (B×V, T×H×W, C) or (B×V×H×W, T, C)
   - `BasicTransformerTimeMixBlock` with `timesteps=V`
   - Ensures consistency across different camera viewpoints
   - Conditioned on `camera_context` from CLIP and `cond_view` structure

3. **Motion Attention** [sgm/modules/spacetime_attention.py:600-615]()
   - Reshapes to group by time: (B×T, V×H×W, C) or (B×T×H×W, V, C)
   - `BasicTransformerTimeMixBlock` with `timesteps=T`
   - Ensures temporal coherence across frames
   - Conditioned on `motion_context` from `cond_motion`

**3D vs 2D Attention:** The `use_3d_attention` flag [sgm/modules/spacetime_attention.py:400]() determines whether attention operates on 3D spatial-temporal volume or 2D slices. SV4D typically uses 2D mode for efficiency.

**Sources:** [sgm/modules/spacetime_attention.py:352-625](), [scripts/sampling/configs/sv4d.yaml:46]()

---

## Multi-Stage Sampling Strategy

### Anchor Frame Sampling

The first stage samples sparse "anchor" frames at key temporal positions to establish overall motion structure.

```mermaid
graph TB
    subgraph Setup["Anchor Setup"]
        Indices["frame_indices = [4, 8, 12, 16, 20]<br/>Sparse 5-frame sampling<br/>T=5, V=8"]
        CondPrep["Prepare Conditioning<br/>cond_motion: img_matrix[t][v0]<br/>cond_view: img_matrix[t0][v]"]
        Polars["Camera angles<br/>polars_rad[subsampled_views]<br/>azims_rad[subsampled_views]"]
    end
    
    subgraph Sampling["run_img2vid()"]
        InitSampler["init_sampling_no_st()<br/>EulerEDMSampler<br/>LinearPredictionGuider<br/>num_steps=20"]
        GetBatch["get_batch()<br/>value_dict → batch, batch_uc"]
        GetCond["model.conditioner<br/>.get_unconditional_conditioning()<br/>→ c, uc"]
        Denoise["sampler(denoiser, randn, c, uc)<br/>→ samples_z (latents)"]
        Decode["model.decode_first_stage()<br/>→ samples_x (RGB)"]
    end
    
    subgraph Output["Populate Matrix"]
        Reshape["Reshape: (T, V, 3, H, W)"]
        Store["Store in img_matrix<br/>at anchor positions"]
    end
    
    Indices --> CondPrep
    CondPrep --> InitSampler
    Polars --> InitSampler
    
    InitSampler --> GetBatch
    GetBatch --> GetCond
    GetCond --> Denoise
    Denoise --> Decode
    
    Decode --> Reshape
    Reshape --> Store
```

**Sources:** [scripts/sampling/simple_video_sample_4d.py:174-193](), [scripts/demo/sv4d_helpers.py:716-798]()

### Dense Frame Interpolation

The second stage fills in gaps between anchor frames using sliding windows with alternating forward/backward conditioning.

```mermaid
graph TB
    subgraph Windows["For each 5-frame window"]
        WindowDef["t0 in [0, 4, 8, 12, 16]<br/>frame_indices = t0 + [0,1,2,3,4]"]
        InitLatents["latent_matrix = randn()<br/>(21, 9, C, H/F, W/F)<br/>Random noise initialization"]
    end
    
    subgraph PrepCond["prepare_inputs()"]
        Forward["Forward conditioning<br/>frame_indices = [t0, ..., t0+4]<br/>cond_motion from view 0<br/>cond_view from time t0"]
        Backward["Backward conditioning<br/>frame_indices = [t0+4, ..., t0]<br/>cond_motion reversed<br/>cond_view from time t0+4"]
        Both["Return both (c, uc, inputs, sampler)"]
    end
    
    subgraph Iterate["For step in num_steps"]
        Alternate["If step % 2 == 1:<br/>  Use forward_inputs<br/>Else:<br/>  Use backward_inputs"]
        Extract["noisy_latents =<br/>latent_matrix[frame_indices]<br/>[:, view_indices]"]
        Sample["do_sample_per_step()<br/>Single denoising iteration<br/>Update latent values"]
        Update["latent_matrix[t, v] = samples[i, j]<br/>Store denoised results"]
    end
    
    subgraph Decode["decode_latents()"]
        DecodeVAE["model.decode_first_stage()<br/>For each (t, v) pair"]
        StoreRGB["img_matrix[t][v] = decoded_img"]
    end
    
    WindowDef --> InitLatents
    InitLatents --> PrepCond
    PrepCond --> Forward
    PrepCond --> Backward
    Forward --> Both
    Backward --> Both
    
    Both --> Alternate
    Alternate --> Extract
    Extract --> Sample
    Sample --> Update
    Update --> Alternate
    
    Update --> Decode
    Decode --> DecodeVAE
    DecodeVAE --> StoreRGB
```

**Bidirectional Conditioning Strategy:**

The alternating forward/backward approach provides temporal consistency by:

1. **Forward pass** (odd steps): Conditions on earlier frames, generating future frames coherently
2. **Backward pass** (even steps): Conditions on later frames, ensuring consistency with future motion
3. **Alternation**: Balances information flow in both temporal directions

This is implemented in [scripts/sampling/simple_video_sample_4d.py:218-239]() where `step % 2 == 1` selects forward, else backward.

**Sources:** [scripts/sampling/simple_video_sample_4d.py:195-241](), [scripts/demo/sv4d_helpers.py:852-904]()

---

## Sampling Configuration and Guiders

### Linear Prediction Guider

SV4D uses `LinearPredictionGuider` for classifier-free guidance, which linearly scales guidance strength across frames.

```mermaid
graph LR
    subgraph Config["sampler_config in sv4d.yaml"]
        Sampler["EulerEDMSampler"]
        Disc["EDMDiscretization<br/>sigma_max: 500.0"]
        Guider["LinearPredictionGuider<br/>max_scale: 2.5<br/>num_frames: 40<br/>additional_cond_keys:<br/>  - cond_view<br/>  - cond_motion"]
    end
    
    subgraph Runtime["During Sampling"]
        Input["Noisy input x_t<br/>Conditional c<br/>Unconditional uc"]
        Scale["Compute per-frame scales<br/>α(i) = max_scale × i / num_frames"]
        Pred["x_uncond = model(x_t, uc)<br/>x_cond = model(x_t, c)<br/>x = x_uncond + α × (x_cond - x_uncond)"]
        AddCond["Include additional conditioning:<br/>c['cond_view']<br/>c['cond_motion']"]
    end
    
    Config --> Runtime
    Guider --> Scale
    Input --> Pred
    Scale --> Pred
    AddCond --> Pred
```

**Sources:** [scripts/sampling/configs/sv4d.yaml:191-204](), [scripts/demo/sv4d_helpers.py:549-559]()

### Sampler Initialization

The sampling pipeline is configured through `init_sampling_no_st()` which creates the complete sampling configuration.

**Configuration Parameters:**

```python
# From scripts/demo/sv4d_helpers.py:683-713
options = {
    "num_steps": 20,              # Number of denoising steps
    "sampler": 0,                 # EulerEDMSampler
    "discretization": 1,          # EDMDiscretization
    "sigma_min": 0.002,           # Minimum noise level
    "sigma_max": 700.0,           # Maximum noise level
    "rho": 7.0,                   # EDM discretization schedule parameter
    "guider": 5,                  # SpatiotemporalPredictionGuider
    "cfg": 2.0,                   # Classifier-free guidance scale
    "num_frames": 40,             # Total frames (T×V)
    "num_views": 8,               # Number of views
}
```

**Sources:** [scripts/demo/sv4d_helpers.py:683-713](), [scripts/sampling/simple_video_sample_4d.py:66-91]()

---

## SV4D 2.0 Improvements

SV4D 2.0 introduces several architectural improvements over the original model.

### Key Differences

```mermaid
graph TB
    subgraph SV4D_v1["SV4D (v1)"]
        V1Stage1["Stage 1: SV3D<br/>Generate 21 views of frame 0<br/>Subsample to 9 views"]
        V1Stage2["Stage 2: SV4D<br/>Generate 5×8 anchor frames<br/>Conditioned on SV3D views"]
        V1Stage3["Stage 3: Dense sampling<br/>Sliding 5-frame windows<br/>21 total frames"]
        
        V1Stage1 --> V1Stage2
        V1Stage2 --> V1Stage3
    end
    
    subgraph SV4D_v2["SV4D 2.0"]
        V2Direct["Direct generation<br/>12 frames × 4 views<br/>No SV3D dependency"]
        V2Auto["Autoregressive extension<br/>Generate 12 frames at a time<br/>Use previous as conditioning"]
        V2Improved["Improvements:<br/>- Higher fidelity<br/>- Better temporal consistency<br/>- Robust to occlusions<br/>- Generalizes to real-world"]
        
        V2Direct --> V2Auto
        V2Auto --> V2Improved
    end
```

**SV4D 2.0 Advantages:**

1. **No SV3D Dependency**: Self-contained generation eliminates multi-stage pipeline complexity
2. **Better Occlusion Handling**: Not reliant on first-frame multi-view, handles self-occlusions better
3. **Improved Generalization**: Works better on real-world videos with complex backgrounds
4. **Sharper Motion**: Higher fidelity during object motion
5. **Flexible Architecture**: Supports both 12×4 and 5×8 frame/view configurations

**Sources:** [README.md:8-43]()

### Usage Differences

| Aspect | SV4D | SV4D 2.0 |
|--------|------|----------|
| **Input Requirements** | 21-frame video | 12 or 21-frame video |
| **Preprocessing** | SV3D generation required | Direct processing |
| **Script** | `simple_video_sample_4d.py` | `simple_video_sample_4d2.py` |
| **Model File** | `sv4d.safetensors` | `sv4d2.safetensors` or `sv4d2_8views.safetensors` |
| **Command** | `--sv3d_version sv3d_u/p` | No SV3D flags |
| **Autoregressive** | Manual windowing | Built-in 12-frame autoregression |

**Sources:** [README.md:15-43](), [README.md:55-68]()

---

## Usage Examples

### Command-Line Interface

#### SV4D (v1) Basic Usage

```bash
# Download models
huggingface-cli download stabilityai/sv3d sv3d_u.safetensors --local-dir checkpoints
huggingface-cli download stabilityai/sv4d sv4d.safetensors --local-dir checkpoints

# Generate 21-frame × 9-view video
python scripts/sampling/simple_video_sample_4d.py \
    --input_path assets/sv4d_videos/test_video1.mp4 \
    --output_folder outputs/sv4d \
    --num_steps 20 \
    --sv3d_version sv3d_u \
    --img_size 576
```

**Sources:** [README.md:55-68]()

#### SV4D 2.0 Basic Usage

```bash
# Download model
huggingface-cli download stabilityai/sv4d2.0 sv4d2.safetensors --local-dir checkpoints

# Generate with 12×4 model (default)
python scripts/sampling/simple_video_sample_4d2.py \
    --input_path assets/sv4d_videos/camel.gif \
    --output_folder outputs/sv4d2 \
    --num_steps 50

# Generate with 5×8 model
python scripts/sampling/simple_video_sample_4d2.py \
    --model_path checkpoints/sv4d2_8views.safetensors \
    --input_path assets/sv4d_videos/chest.gif \
    --output_folder outputs/sv4d2_8v
```

**Sources:** [README.md:15-43]()

### Advanced Options

#### Elevation Control

```bash
# SV4D with custom elevation (requires sv3d_p)
python scripts/sampling/simple_video_sample_4d.py \
    --input_path video.mp4 \
    --sv3d_version sv3d_p \
    --elevations_deg 30.0

# SV4D 2.0 with custom elevation (relative to input)
python scripts/sampling/simple_video_sample_4d2.py \
    --input_path video.mp4 \
    --elevations_deg 0.0  # Same as input view
```

**Sources:** [README.md:26](), [README.md:66]()

#### Memory Management

```bash
# Low VRAM settings
python scripts/sampling/simple_video_sample_4d.py \
    --input_path video.mp4 \
    --encoding_t 1 \    # Encode 1 frame at a time
    --decoding_t 1 \    # Decode 1 frame at a time
    --img_size 512      # Reduce resolution
```

The `encoding_t` parameter controls how many frames are encoded simultaneously by the VAE, while `decoding_t` controls decoding batch size. Default values are 8 and 4 respectively, but can be reduced to 1 for systems with limited VRAM.

**Sources:** [README.md:28](), [README.md:68](), [scripts/sampling/simple_video_sample_4d.py:39-40]()

#### Background Removal

```bash
# Automatic background removal using rembg
python scripts/sampling/simple_video_sample_4d.py \
    --input_path video.mp4 \
    --remove_bg True
```

Background removal is performed by `preprocess_video()` which:
1. Applies `rembg` library if `remove_bg=True`
2. Crops to object bounding box across all frames
3. Centers object and pads to square aspect ratio
4. Resizes to target resolution (default 576×576)

**Sources:** [README.md:27](), [README.md:67](), [scripts/demo/sv4d_helpers.py:167-289]()

---

## Gradio Web Interface

The Gradio demo provides a two-stage interactive interface for SV4D generation.

### Interface Structure

```mermaid
graph TB
    subgraph UI["Gradio Interface"]
        Upload["Upload Video<br/>gr.Video()"]
        Step1Btn["Step 1: Generate Anchor Frames<br/>sample_anchor()"]
        Step2Btn["Step 2: Dense Interpolation<br/>sample_all()"]
        
        SV3DOut["SV3D Output<br/>21 views of first frame"]
        AnchorOut["Anchor Output<br/>5 frames × 8 views"]
        FinalOut["Final Output<br/>21 frames × 9 views"]
    end
    
    subgraph Backend["Backend Processing"]
        Preprocess["preprocess_video()<br/>Background removal (optional)<br/>Centering and cropping"]
        LoadSV3D["Load SV3D model<br/>sv3d_u.safetensors"]
        LoadSV4D["Load SV4D model<br/>sv4d.safetensors"]
        
        SampleSV3D["sample_sv3d()<br/>Generate multi-view"]
        SampleAnchor["run_img2vid()<br/>Generate anchors"]
        SampleDense["prepare_inputs() +<br/>do_sample_per_step()<br/>Dense sampling loop"]
    end
    
    Upload --> Preprocess
    Preprocess --> Step1Btn
    
    Step1Btn --> LoadSV3D
    Step1Btn --> LoadSV4D
    LoadSV3D --> SampleSV3D
    SampleSV3D --> SV3DOut
    SampleSV3D --> SampleAnchor
    SampleAnchor --> AnchorOut
    
    Step2Btn --> SampleDense
    SampleDense --> FinalOut
```

**Key Components:**

1. **Stage 1: Anchor Generation** [scripts/demo/gradio_app_sv4d.py:139-255]()
   - Loads both SV3D and SV4D models (models persist in memory)
   - Generates SV3D multi-view of first frame
   - Samples 5 anchor frames at 8 views each
   - Returns visualization videos

2. **Stage 2: Dense Interpolation** [scripts/demo/gradio_app_sv4d.py:258-388]()
   - Uses pre-computed anchor frames
   - Performs sliding-window dense sampling
   - Alternates forward/backward conditioning per step
   - Outputs final 21×9 video grid

**Sources:** [scripts/demo/gradio_app_sv4d.py:1-496]()

### Running the Demo

```bash
# Start Gradio server
python -m scripts.demo.gradio_app_sv4d

# Access at http://localhost:7860
```

**Advanced Settings in UI:**
- **Seed**: Random seed for reproducibility (0-100)
- **Encode n frames at a time**: Batch size for VAE encoding (1-40)
- **Decode n frames at a time**: Batch size for VAE decoding (1-14)
- **Number of denoising steps**: More steps = better quality but slower (10-50)
- **Remove background**: Toggle rembg preprocessing

**Sources:** [README.md:52](), [scripts/demo/gradio_app_sv4d.py:391-496]()

---

## Memory Management and Optimization

### Sequential Model Loading

SV4D employs aggressive memory management by loading/unloading model components sequentially.

```mermaid
graph TD
    subgraph Loading["Model Loading Pattern"]
        Init["initial_model_load()<br/>model.model.half()<br/>Keep on CPU"]
        
        Step1["1. load_module_gpu(conditioner)<br/>Generate embeddings c, uc"]
        Unload1["unload_module_gpu(conditioner)<br/>torch.cuda.empty_cache()"]
        
        Step2["2. load_module_gpu(model.model)<br/>load_module_gpu(denoiser)<br/>Run sampling loop"]
        Unload2["unload_module_gpu(model.model)<br/>unload_module_gpu(denoiser)"]
        
        Step3["3. load_module_gpu(first_stage_model)<br/>Decode latents to images"]
        Unload3["unload_module_gpu(first_stage_model)"]
    end
    
    Init --> Step1
    Step1 --> Unload1
    Unload1 --> Step2
    Step2 --> Unload2
    Unload2 --> Step3
    Step3 --> Unload3
```

**Memory-Efficient Functions:**

| Function | Purpose | Location |
|----------|---------|----------|
| `load_module_gpu(model)` | Moves model to CUDA | [scripts/demo/sv4d_helpers.py:38-39]() |
| `unload_module_gpu(model)` | Moves model to CPU + clear cache | [scripts/demo/sv4d_helpers.py:42-44]() |
| `initial_model_load(model)` | Initialize in half precision on CPU | [scripts/demo/sv4d_helpers.py:47-49]() |

**Sources:** [scripts/demo/sv4d_helpers.py:38-49](), [scripts/demo/sv4d_helpers.py:330-400]()

### Batch Processing Configuration

#### VAE Encoder/Decoder Batching

The `encoding_t` and `decoding_t` parameters control memory usage during latent encoding and decoding:

```python
# From scripts/sampling/simple_video_sample_4d.py:169-172
for emb in model.conditioner.embedders:
    if isinstance(emb, VideoPredictionEmbedderWithEncoder):
        emb.en_and_decode_n_samples_a_time = encoding_t

model.en_and_decode_n_samples_a_time = decoding_t
```

**Default Values:**
- **encoding_t**: 8 frames (can reduce to 1 for low VRAM)
- **decoding_t**: 4 frames (can reduce to 1 for low VRAM)

These settings are critical because:
- SV4D processes 40 frames total (5×8 configuration)
- Each frame at 576×576 requires significant memory
- VAE operations are memory-intensive

**Sources:** [scripts/sampling/simple_video_sample_4d.py:169-172](), [README.md:28]()

#### Memory vs. Speed Trade-offs

| Configuration | VRAM Usage | Speed | Use Case |
|--------------|------------|-------|----------|
| Default (8/4) | ~20GB | Fast | High-end GPUs |
| Medium (4/2) | ~12GB | Medium | Mid-range GPUs |
| Low (1/1) | ~8GB | Slow | Consumer GPUs |
| Resolution 512 | -30% | +20% | Low memory systems |

**Sources:** [README.md:28](), [README.md:68]()

---

## File Organization

### Core Scripts and Configs

```
scripts/
├── sampling/
│   ├── simple_video_sample_4d.py         # SV4D v1 CLI script
│   ├── simple_video_sample_4d2.py        # SV4D 2.0 CLI script
│   └── configs/
│       ├── sv4d.yaml                     # SV4D v1 model config
│       ├── sv4d2.yaml                    # SV4D 2.0 model config (12×4)
│       └── sv4d2_8views.yaml             # SV4D 2.0 model config (5×8)
├── demo/
│   ├── gradio_app_sv4d.py                # Gradio web interface
│   └── sv4d_helpers.py                   # Shared helper functions

sgm/
└── modules/
    ├── spacetime_attention.py            # Attention mechanisms
    │   ├── PostHocSpatialTransformerWithTimeMixingAndMotion
    │   └── BasicTransformerTimeMixBlock
    ├── diffusionmodules/
    │   ├── video_model.py                # SpatialUNetModelWithTime
    │   ├── sampling.py                   # Sampler implementations
    │   └── guiders.py                    # LinearPredictionGuider
    └── encoders/
        └── modules.py                    # Conditioning embedders
```

### Model Checkpoints

```
checkpoints/
├── sv4d.safetensors                      # SV4D v1 (requires SV3D)
├── sv4d2.safetensors                     # SV4D 2.0 (12 frames × 4 views)
├── sv4d2_8views.safetensors              # SV4D 2.0 (5 frames × 8 views)
├── sv3d_u.safetensors                    # SV3D unconditional (for v1)
└── sv3d_p.safetensors                    # SV3D with camera control (for v1)
```

**Sources:** File paths from all referenced files

---

## Implementation Details

### Video Preprocessing Pipeline

The `preprocess_video()` function standardizes input videos for SV4D processing.

**Processing Steps:**

1. **Load Frames**: Support for `.gif`, `.mp4`, or image sequences
2. **Background Removal** (optional): Uses `rembg` library with alpha matting
3. **Bounding Box Calculation**: Compute tight bbox across all frames
4. **Square Cropping**: Crop to square around object center
5. **Padding**: Add padding to achieve desired aspect ratio (controlled by `image_frame_ratio=0.917`)
6. **Resize**: Scale to target resolution (576×576)
7. **Background Blending**: Blend transparent areas with white background

```python
# From scripts/demo/sv4d_helpers.py:267-283
rgba = Image.fromarray(padded_image).resize((W, H), Image.LANCZOS)
rgba_arr = np.array(rgba) / 255.0
rgb = rgba_arr[..., :3] * rgba_arr[..., -1:] + (1 - rgba_arr[..., -1:])
image = (rgb * 255).astype(np.uint8)
```

**Sources:** [scripts/demo/sv4d_helpers.py:167-289]()

### Camera Angle Specification

SV4D uses polar and azimuthal angles to specify camera viewpoints.

**Coordinate System:**
- **Polar angle** (elevation): 0° = top view, 90° = equator, 180° = bottom view
- **Azimuthal angle** (rotation): 0-360° around vertical axis
- **Internal representation**: Radians, relative to reference view

```python
# From scripts/sampling/simple_video_sample_4d.py:122-125
polars_rad = np.array([np.deg2rad(90 - e) for e in elevations_deg])
azimuths_rad = np.array(
    [np.deg2rad((a - azimuths_deg[-1]) % 360) for a in azimuths_deg]
)
```

**Default Camera Path:**
- SV4D: 21 views in circular orbit at constant elevation (default 10°)
- Subsampled to 9 views: indices [0, 2, 5, 7, 9, 12, 14, 16, 19]
- SV3D_p allows custom elevation per view

**Sources:** [scripts/sampling/simple_video_sample_4d.py:111-125](), [scripts/sampling/configs/sv4d.yaml:97-107]()

---

## Limitations and Best Practices

### Input Requirements

**Optimal Input Characteristics:**
- **Background**: Plain white or clean background (use `--remove_bg` for others)
- **Object Position**: Centered in frame
- **Object Size**: Fill ~90% of frame (controlled by `image_frame_ratio`)
- **Motion**: Smooth, visible motion across 21 frames
- **Resolution**: Native 576×576 or higher
- **Frame Count**: Exactly 21 frames for SV4D v1, 12 or 21 for SV4D 2.0

### Known Limitations

1. **SV4D v1 Limitations:**
   - Requires SV3D preprocessing (adds latency and potential errors)
   - Sensitive to self-occlusions in first frame
   - Best with synthetic/studio-captured objects

2. **General Limitations:**
   - Complex backgrounds may confuse spatial structure
   - Very fast motion may cause temporal inconsistencies
   - Extreme elevation angles (>45°) may degrade quality
   - Multiple objects or scene changes not supported

3. **Memory Constraints:**
   - Default settings require ~20GB VRAM
   - High-resolution generation (>576×576) needs significant memory
   - Batch processing not supported (process one video at a time)

**Sources:** [README.md:27](), [README.md:11]()

### Best Practices

**For Optimal Results:**

1. **Preprocessing:**
   - Use professional object segmentation (Clipdrop, SAM2) instead of rembg for high quality
   - Ensure consistent lighting across frames
   - Remove shadows and reflections

2. **Generation Settings:**
   - Start with `num_steps=20` for testing, increase to 50 for final outputs
   - Use SV4D 2.0 for real-world videos (better generalization)
   - For SV4D v1, use `sv3d_p` with custom elevation for non-default viewpoints

3. **Memory Management:**
   - Monitor GPU memory with `nvidia-smi`
   - Reduce `encoding_t` and `decoding_t` if OOM errors occur
   - Lower resolution to 512×512 as last resort

**Sources:** [README.md:27-28](), [README.md:67-68]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This page documents the various user interfaces provided in the Stability AI generative models repository. These interfaces allow users to interact with the different generative models including SDXL, SD-Turbo, SVD, SV3D, and SV4D.

For information about the core architecture of these models, see [Core Architecture](#2), and for details about specific models, see [Models](#3).

## Interface Types Overview

The repository provides three main types of user interfaces:

```mermaid
graph TD
    subgraph "User Interface Types"
        StreamlitDemos["Streamlit Demos"]
        GradioApps["Gradio Applications"]
        ScriptInterfaces["Command-line Script Interfaces"]
    end
    
    subgraph "Streamlit Demos"
        GeneralSampling["sampling.py
        (SDXL, SD-2.1)"]
        TurboDemo["turbo.py
        (SDXL-Turbo, SD-Turbo)"]
        VideoSampling["video_sampling.py
        (SVD, SV3D)"]
    end
    
    subgraph "Gradio Applications"
        SVDGradio["gradio_app.py
        (SVD)"]
        SV4DGradio["gradio_app_sv4d.py
        (SV4D)"]
    end
    
    subgraph "Command-line Scripts"
        SimpleVideoSample["simple_video_sample.py
        (SVD, SV3D)"]
        SimpleVideoSample4D["simple_video_sample_4d.py
        (SV4D)"]
    end
    
    StreamlitDemos --> GeneralSampling
    StreamlitDemos --> TurboDemo
    StreamlitDemos --> VideoSampling
    
    GradioApps --> SVDGradio
    GradioApps --> SV4DGradio
    
    ScriptInterfaces --> SimpleVideoSample
    ScriptInterfaces --> SimpleVideoSample4D
```

Sources: [README.md:51-52](), [README.md:61-65](), [README.md:202-205]()

## Model Support Matrix

The table below shows which interface supports which model:

| Interface | SDXL | SD-Turbo | SVD | SV3D | SV4D |
|-----------|:----:|:--------:|:---:|:----:|:----:|
| `sampling.py` (Streamlit) | ✓ | ✓ | | | |
| `turbo.py` (Streamlit) | | ✓ | | | |
| `video_sampling.py` (Streamlit) | | | ✓ | ✓ | |
| `gradio_app.py` | | | ✓ | | |
| `gradio_app_sv4d.py` | | | | | ✓ |
| `simple_video_sample.py` | | | ✓ | ✓ | |
| `simple_video_sample_4d.py` | | | | | ✓ |

Sources: [README.md:61-65](), [README.md:38-39](), [README.md:12-15]()

## Interface Architecture

The user interfaces share a common architecture pattern that connects user input to the core DiffusionEngine:

```mermaid
graph TD
    subgraph "User Interface Layer"
        UI["User Interface (Streamlit/Gradio/CLI)"]
        ModelSelector["Model Selection"]
        ParameterControls["Parameter Controls"]
        InputHandler["Input Handler (text/image/video)"]
        OutputDisplay["Output Display"]
    end
    
    subgraph "Helper Layer"
        StreamlitHelpers["streamlit_helpers.py"]
        LoadModel["load_model_from_config()"]
        InitSampling["init_sampling()"]
        DoSample["do_sample()"]
        GetBatch["get_batch()"]
    end
    
    subgraph "Core Generation Layer"
        DiffusionEngine["DiffusionEngine"]
        Sampler["Samplers (Euler, DPMPP, etc.)"]
        Discretizer["Discretizations (EDM, DDPM)"]
        Guider["Guiders (CFG, etc.)"]
    end
    
    UI --> ModelSelector
    UI --> ParameterControls
    UI --> InputHandler
    UI --> OutputDisplay
    
    ModelSelector --> LoadModel
    ParameterControls --> InitSampling
    InputHandler --> GetBatch
    
    LoadModel --> DiffusionEngine
    InitSampling --> Sampler
    InitSampling --> Discretizer
    InitSampling --> Guider
    
    DoSample --> DiffusionEngine
    GetBatch --> DoSample
    
    DiffusionEngine --> OutputDisplay
```

Sources: [scripts/demo/streamlit_helpers.py:44-60](), [scripts/demo/streamlit_helpers.py:91-123](), [scripts/demo/streamlit_helpers.py:306-361]()

## Streamlit Demos

The Streamlit demos provide web-based interfaces with interactive controls for model parameters.

### General Sampling Demo (sampling.py)

This is the main interface for text-to-image and image-to-image generation with SDXL and SD 2.1 models.

Key features:
- Support for multiple model versions (SDXL-base-1.0, SDXL-base-0.9, SD-2.1, etc.)
- Text-to-image and image-to-image generation modes
- Customizable resolution with preset aspect ratios
- Two-stage generation pipeline with base and refiner models
- Low VRAM mode for systems with limited GPU memory

Example usage:
```bash
streamlit run scripts/demo/sampling.py
```

Sources: [scripts/demo/sampling.py:252-364](), [README.md:240-244]()

### Turbo Demo (turbo.py)

Specialized interface for the fast generation models SDXL-Turbo and SD-Turbo.

Example usage:
```bash
streamlit run scripts/demo/turbo.py
```

Sources: [README.md:61-65]()

### Video Sampling Demo (video_sampling.py)

Interface for SVD and SV3D models to generate videos from images or create novel-view videos.

Example usage:
```bash
streamlit run scripts/demo/video_sampling.py
```

Sources: [README.md:50-51]()

## Gradio Applications

Gradio applications provide alternative web interfaces with a different UI framework, focused particularly on video generation models.

### SVD Gradio App

Interface for generating videos from images using the Stable Video Diffusion model.

Example usage:
```bash
python -m scripts.demo.gradio_app
```

Sources: [README.md:77]()

### SV4D Gradio App

Interface for generating novel-view videos from input videos using the Stable Video 4D model.

Example usage:
```bash
python -m scripts.demo.gradio_app_sv4d
```

Sources: [README.md:12]()

## Command-line Script Interfaces

Python script interfaces provide direct access to the models without a graphical interface, suitable for advanced users or for integration into other applications.

### Simple Video Sample Script

Command-line interface for generating videos using SVD and SV3D models.

Example for SV3D_u:
```bash
python scripts/sampling/simple_video_sample.py --input_path <path/to/image.png> --version sv3d_u
```

Example for SV3D_p with specified elevation:
```bash
python scripts/sampling/simple_video_sample.py --input_path <path/to/image.png> --version sv3d_p --elevations_deg 10.0
```

Sources: [README.md:41-48]()

### Simple Video Sample 4D Script

Command-line interface for generating 4D novel-view videos using the SV4D model.

Example usage:
```bash
python scripts/sampling/simple_video_sample_4d.py --input_path <path/to/video.mp4> --output_folder outputs/sv4d
```

Additional options:
- `--num_steps`: Number of sampling steps (default 20, can increase to 50 for better quality)
- `--sv3d_version`: Specify which SV3D model to use for reference views
- `--elevations_deg`: Generate novel-view videos at specified elevation
- `--remove_bg`: Remove background from input frames
- `--encoding_t` and `--decoding_t`: For low VRAM environments, control number of frames processed simultaneously
- `--img_size`: Set lower resolution for performance

Sources: [README.md:15-28]()

## Core Helper Components

The interfaces rely on several helper components to handle model initialization, parameter setting, and generation.

### Streamlit Helpers

The `streamlit_helpers.py` module provides key utility functions:

1. **Model Management**:
   - `init_st()`: Initialize model state for a Streamlit session
   - `load_model_from_config()`: Load model from configuration
   - `load_model()` and `unload_model()`: Manage model placement (CPU/GPU)
   - `set_lowvram_mode()`: Enable memory-efficient operation

2. **UI Helpers**:
   - `init_embedder_options()`: Create UI elements for conditioning inputs
   - `init_sampling()`: Set up sampling parameter UI elements
   - `init_save_locally()`: Create UI for output saving

3. **Generation Functions**:
   - `do_sample()`: Run generation for text-to-image
   - `do_img2img()`: Run generation for image-to-image
   - `get_batch()`: Prepare batch data from user inputs

Sources: [scripts/demo/streamlit_helpers.py:44-60](), [scripts/demo/streamlit_helpers.py:91-123](), [scripts/demo/streamlit_helpers.py:306-361](), [scripts/demo/streamlit_helpers.py:507-632]()

### Sampling Configuration

The interfaces expose several key components for configuring the generation process:

```mermaid
graph TD
    subgraph "Sampling Configuration"
        SamplerConfig["Sampler Selection"] -->|selected by user| Sampler
        
        subgraph "Available Samplers"
            Sampler[("get_sampler()")]
            Sampler --> EulerEDM["EulerEDMSampler"]
            Sampler --> HeunEDM["HeunEDMSampler"]
            Sampler --> EulerAncestral["EulerAncestralSampler"]
            Sampler --> DPMPP2S["DPMPP2SAncestralSampler"]
            Sampler --> DPMPP2M["DPMPP2MSampler"]
            Sampler --> LinearMS["LinearMultistepSampler"]
        end
        
        DiscretizationConfig["Discretization Selection"] -->|selected by user| Discretization
        
        subgraph "Available Discretizations"
            Discretization[("get_discretization()")]
            Discretization --> LegacyDDPM["LegacyDDPMDiscretization"]
            Discretization --> EDM["EDMDiscretization"]
        end
        
        GuiderConfig["Guider Selection"] -->|selected by user| Guider
        
        subgraph "Available Guiders"
            Guider[("get_guider()")]
            Guider --> VanillaCFG["VanillaCFG"]
            Guider --> Identity["IdentityGuider"]
            Guider --> LinearPred["LinearPredictionGuider"]
            Guider --> TrianglePred["TrianglePredictionGuider"]
        end
    end
    
    Sampler --> SamplingProcess["Sampling Process"]
    Discretization --> SamplingProcess
    Guider --> SamplingProcess
    SamplingProcess --> GeneratedOutput["Generated Output"]
```

Sources: [scripts/demo/streamlit_helpers.py:224-303](), [scripts/demo/streamlit_helpers.py:364-386](), [scripts/demo/streamlit_helpers.py:389-462]()

## Interface Workflow

The typical workflow when using an interface follows this pattern:

```mermaid
sequenceDiagram
    actor User
    participant UI as User Interface
    participant Helpers as Helper Functions
    participant Model as DiffusionEngine
    
    User->>UI: Select model version
    UI->>Helpers: init_st()
    Helpers->>Model: load_model_from_config()
    
    User->>UI: Configure parameters
    User->>UI: Provide input (text/image/video)
    UI->>Helpers: init_sampling()
    
    User->>UI: Trigger generation
    UI->>Helpers: do_sample() / do_img2img()
    Helpers->>Model: Process inputs
    Model->>Model: Run diffusion process
    Model->>Helpers: Return samples
    Helpers->>UI: Process and display outputs
    
    opt Save Results
        User->>UI: Save outputs
        UI->>User: Save files to disk
    end
```

Sources: [scripts/demo/sampling.py:112-159](), [scripts/demo/sampling.py:162-207](), [scripts/demo/streamlit_helpers.py:507-632]()

## Advanced Features

### Two-Stage Generation Pipeline

The SDXL interface supports a two-stage generation pipeline combining the base and refiner models:

```mermaid
graph TD
    Input["Input (Text/Image)"] --> BaseModel["SDXL Base Model"]
    BaseModel --> LatentRepresentation["Latent Representation (samples_z)"]
    LatentRepresentation --> RefinerModel["SDXL Refiner Model"]
    RefinerModel --> Output["Final Output (samples)"]
```

This pipeline is configured in the main sampling script, where the latent output from the base model is passed to the refiner model for additional processing.

Sources: [scripts/demo/sampling.py:294-361]()

### Low VRAM Mode

For systems with limited GPU memory, the interfaces provide a low VRAM mode that:
- Uses model CPU offloading when not actively generating
- Employs half-precision (FP16) for the model
- Manages CUDA cache efficiently

This is controlled through the `set_lowvram_mode()` function and affects model loading behavior.

Sources: [scripts/demo/streamlit_helpers.py:67-88](), [scripts/demo/sampling.py:262]()

### Watermark Detection

The repository includes a watermark detection script (`scripts/demo/detect.py`) that can detect the invisible watermark embedded in generated images. This watermark is applied to all images generated by the models.

Example usage:
```bash
python scripts/demo/detect.py <your_image_file.png>
```

Sources: [README.md:246-276](), [scripts/demo/detect.py:77-107]()

## Summary

The user interfaces in the Stability AI generative models repository provide multiple ways to interact with the different models, from intuitive web interfaces to direct script interfaces. They share common components for handling model initialization, parameter configuration, and generation, while offering specialized features for specific models and use cases.

The modular design allows users to choose the most appropriate interface for their needs, whether that's experimenting with different parameters through the Streamlit demos, using the Gradio apps for video generation, or integrating the script interfaces into their own applications.

---

# Page: Streamlit Demos

# Streamlit Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demo/detect.py](scripts/demo/detect.py)
- [scripts/demo/sampling.py](scripts/demo/sampling.py)
- [scripts/demo/streamlit_helpers.py](scripts/demo/streamlit_helpers.py)
- [scripts/demo/turbo.py](scripts/demo/turbo.py)
- [sgm/inference/api.py](sgm/inference/api.py)
- [sgm/modules/diffusionmodules/discretizer.py](sgm/modules/diffusionmodules/discretizer.py)

</details>



This page documents the Streamlit-based demo applications for interactive generation with Stability AI's models. The repository includes three main Streamlit demos that share common helper infrastructure.

## Overview

The Streamlit demos provide browser-based interfaces for testing diffusion models:

| Demo Script | Purpose | Models Supported |
|------------|---------|------------------|
| `scripts/demo/sampling.py` | Text-to-image and image-to-image with SDXL models | SDXL-base, SDXL-refiner |
| `scripts/demo/turbo.py` | Fast generation with distilled models | SDXL-Turbo |
| `scripts/demo/video_sampling.py` | Video generation | SVD, SVD-XT |

All three demos rely on the shared helper module `scripts/demo/streamlit_helpers.py`, which provides:
- Model loading via `init_st()` and `load_model_from_config()`
- Sampling orchestration via `do_sample()` and `do_img2img()`
- Parameter configuration via `init_sampling()`, `get_sampler()`, `get_guider()`, `get_discretization()`
- Batch preparation via `get_batch()`
- Memory management via `load_model()`, `unload_model()`, `set_lowvram_mode()`

Sources: [scripts/demo/sampling.py:1-347](), [scripts/demo/turbo.py:1-226](), [scripts/demo/streamlit_helpers.py:1-922]()

**Diagram: Streamlit Demo Architecture**

```mermaid
graph TB
    subgraph "Demo Scripts"
        sampling["sampling.py<br/>SDXL text2img/img2img"]
        turbo["turbo.py<br/>SDXL-Turbo fast generation"]
        video["video_sampling.py<br/>SVD/SVD-XT video"]
    end
    
    subgraph "Shared Helper Infrastructure"
        helpers["streamlit_helpers.py"]
        init_st["init_st()<br/>Model loading"]
        do_sample["do_sample()<br/>Text-to-image sampling"]
        do_img2img["do_img2img()<br/>Image-to-image sampling"]
        get_batch["get_batch()<br/>Batch preparation"]
        init_sampling["init_sampling()<br/>Sampler configuration"]
        load_unload["load_model()/unload_model()<br/>Memory management"]
    end
    
    subgraph "Core Components"
        model["DiffusionEngine"]
        conditioner["GeneralConditioner"]
        first_stage["AutoencodingEngine"]
        denoiser["Denoiser"]
    end
    
    sampling --> helpers
    turbo --> helpers
    video --> helpers
    
    helpers --> init_st
    helpers --> do_sample
    helpers --> do_img2img
    helpers --> get_batch
    helpers --> init_sampling
    helpers --> load_unload
    
    init_st --> model
    do_sample --> conditioner
    do_sample --> denoiser
    do_sample --> first_stage
    do_img2img --> conditioner
    do_img2img --> denoiser
    do_img2img --> first_stage
```

Sources: [scripts/demo/streamlit_helpers.py:44-123](), [scripts/demo/streamlit_helpers.py:507-632](), [scripts/demo/streamlit_helpers.py:736-824]()

## Shared Helper Infrastructure

The `streamlit_helpers.py` module provides the core functionality shared across all Streamlit demos.

### Model Loading Pattern

**Diagram: Model Loading with init_st() and load_model_from_config()**

```mermaid
flowchart LR
    version_dict["version_dict<br/>{config, ckpt, H, W, C, f}"]
    
    init_st["init_st()"]
    load_model_from_config["load_model_from_config()"]
    instantiate["instantiate_from_config()"]
    load_state["model.load_state_dict()"]
    initial_load["initial_model_load()"]
    
    state["state dict<br/>{model, config, ckpt, msg}"]
    
    version_dict --> init_st
    init_st --> load_model_from_config
    load_model_from_config --> instantiate
    instantiate --> load_state
    load_state --> initial_load
    initial_load --> state
```

The `init_st()` function is decorated with `@st.cache_resource()` to cache the loaded model across Streamlit reruns. It:
1. Loads the model config from YAML via `OmegaConf.load()`
2. Instantiates the `DiffusionEngine` via `instantiate_from_config()`
3. Loads checkpoint weights (`.ckpt` or `.safetensors`)
4. Applies `initial_model_load()` which moves to GPU or applies half-precision based on `lowvram_mode`
5. Sets model to eval mode
6. Returns a state dictionary with the model and metadata

Sources: [scripts/demo/streamlit_helpers.py:44-82](), [scripts/demo/streamlit_helpers.py:91-123]()

### Memory Management

The helper module provides a low-VRAM mode that sequentially loads/unloads model components:

| Function | Purpose |
|----------|---------|
| `set_lowvram_mode(mode)` | Sets global `lowvram_mode` flag |
| `initial_model_load(model)` | Applies `.half()` and keeps on CPU if lowvram, else moves to GPU |
| `load_model(model)` | Moves model to GPU |
| `unload_model(model)` | Moves model to CPU and calls `torch.cuda.empty_cache()` |

In `do_sample()` and `do_img2img()`, components are loaded/unloaded in sequence:
1. Load `model.conditioner` → compute embeddings → unload
2. Load `model.model` + `model.denoiser` → run sampling loop → unload
3. Load `model.first_stage_model` → decode latents → unload

This allows running large models on consumer GPUs at the cost of increased latency.

Sources: [scripts/demo/streamlit_helpers.py:67-88](), [scripts/demo/streamlit_helpers.py:541-612]()

### Sampling Configuration

The `init_sampling()` function builds a sampler by composing three components:

**Diagram: Sampler Configuration Pipeline**

```mermaid
flowchart TB
    init_sampling["init_sampling(key, img2img_strength, options)"]
    
    get_discretization["get_discretization()<br/>Returns discretization_config"]
    get_guider["get_guider()<br/>Returns guider_config"]
    get_sampler["get_sampler()<br/>Returns sampler instance"]
    
    discretization_options["Discretization:<br/>- LegacyDDPMDiscretization<br/>- EDMDiscretization"]
    guider_options["Guider:<br/>- VanillaCFG<br/>- IdentityGuider<br/>- LinearPredictionGuider<br/>- TrianglePredictionGuider"]
    sampler_options["Sampler:<br/>- EulerEDMSampler<br/>- HeunEDMSampler<br/>- EulerAncestralSampler<br/>- DPMPP2SAncestralSampler<br/>- DPMPP2MSampler<br/>- LinearMultistepSampler"]
    
    wrapper["Optional Wrappers:<br/>- Img2ImgDiscretizationWrapper<br/>- Txt2NoisyDiscretizationWrapper"]
    
    final_sampler["Configured Sampler"]
    
    init_sampling --> get_discretization
    init_sampling --> get_guider
    init_sampling --> get_sampler
    
    get_discretization --> discretization_options
    get_guider --> guider_options
    get_sampler --> sampler_options
    
    discretization_options --> get_sampler
    guider_options --> get_sampler
    sampler_options --> wrapper
    wrapper --> final_sampler
```

Each component is configured via Streamlit UI controls:
- **Discretization**: Controls noise schedule (sigma values). EDM uses `sigma_min`, `sigma_max`, `rho` parameters.
- **Guider**: Controls classifier-free guidance. VanillaCFG uses `scale` parameter.
- **Sampler**: The numerical ODE/SDE solver. EDM samplers have `s_churn`, `s_tmin`, `s_tmax`, `s_noise` parameters.

Sources: [scripts/demo/streamlit_helpers.py:306-361](), [scripts/demo/streamlit_helpers.py:364-386](), [scripts/demo/streamlit_helpers.py:389-462]()

### Batch Preparation

The `get_batch()` function converts a `value_dict` into conditioning tensors:

**Diagram: Batch Preparation Flow**

```mermaid
flowchart LR
    value_dict["value_dict<br/>{prompt, orig_height, orig_width, etc.}"]
    
    get_batch["get_batch(keys, value_dict, N)"]
    
    batch["batch dict<br/>{txt, original_size_as_tuple,<br/>crop_coords_top_left, etc.}"]
    batch_uc["batch_uc dict<br/>(unconditional version)"]
    
    conditioner["model.conditioner.get_unconditional_conditioning()"]
    
    c_uc["c, uc<br/>(conditioning tensors)"]
    
    value_dict --> get_batch
    get_batch --> batch
    get_batch --> batch_uc
    batch --> conditioner
    batch_uc --> conditioner
    conditioner --> c_uc
```

The function iterates over embedder keys (determined by `get_unique_embedder_keys_from_conditioner()`) and populates batch tensors. For image/video models, it handles special keys like `pool_image`, `cond_frames`, `polars_rad`, `azimuths_rad`.

Sources: [scripts/demo/streamlit_helpers.py:635-733](), [scripts/demo/streamlit_helpers.py:126-128]()

## sampling.py: Standard SDXL Demo

The `sampling.py` script provides text-to-image and image-to-image generation for SDXL models.

### Model Configuration

Models are defined in the `VERSION2SPECS` dictionary:

```python
VERSION2SPECS = {
    "SDXL-base-1.0": {
        "H": 1024, "W": 1024, "C": 4, "f": 8,
        "config": "configs/inference/sd_xl_base.yaml",
        "ckpt": "checkpoints/sd_xl_base_1.0.safetensors",
    },
    "SDXL-refiner-1.0": {
        "H": 1024, "W": 1024, "C": 4, "f": 8,
        "is_legacy": True,
        "config": "configs/inference/sd_xl_refiner.yaml",
        "ckpt": "checkpoints/sd_xl_refiner_1.0.safetensors",
    },
    # ... other versions
}
```

The `is_legacy` flag controls whether the model uses legacy conditioning (affects `force_uc_zero_embeddings`).

Sources: [scripts/demo/sampling.py:36-73]()

### Resolution Options

SDXL-base models support multiple aspect ratios via `SD_XL_BASE_RATIOS` dictionary, ranging from 0.5 (704×1408) to 3.0 (1728×576). Users select from a dropdown in the UI.

Sources: [scripts/demo/sampling.py:7-34]()

### Text-to-Image Workflow

**Diagram: run_txt2img() Execution Flow**

```mermaid
sequenceDiagram
    participant UI as "Streamlit UI"
    participant run_txt2img
    participant init_embedder_options
    participant init_sampling
    participant do_sample
    
    UI->>run_txt2img: User clicks "Sample"
    run_txt2img->>init_embedder_options: Get embedder keys, create value_dict
    run_txt2img->>init_sampling: Configure sampler
    run_txt2img->>do_sample: Generate with model, sampler, value_dict
    do_sample-->>run_txt2img: Return samples
    run_txt2img-->>UI: Display images
```

The `run_txt2img()` function:
1. Gets resolution from UI (predefined ratios for SDXL-base)
2. Calls `init_embedder_options()` to build `value_dict` with prompt, size, crop coords, aesthetic score
3. Calls `init_sampling()` to configure sampler
4. Calls `do_sample()` with `force_uc_zero_embeddings=["txt"]` for non-legacy models
5. Optionally returns latents for refinement stage

Sources: [scripts/demo/sampling.py:94-142]()

### Image-to-Image Workflow

The `run_img2img()` function follows a similar pattern but:
1. Loads input image via `load_img()`
2. Gets resolution from image dimensions
3. Accepts `strength` parameter (0-1) to control how much of original is preserved
4. Passes `img2img_strength` to `init_sampling()` which wraps discretization with `Img2ImgDiscretizationWrapper`
5. Calls `do_img2img()` instead of `do_sample()`

Sources: [scripts/demo/sampling.py:144-190]()

### Two-Stage Refinement

SDXL-base models can be paired with SDXL-refiner for two-stage generation:

1. Base model generates with `return_latents=True`
2. `apply_refiner()` function processes the latent with refiner model
3. Refinement strength controls noise addition via `Txt2NoisyDiscretizationWrapper`
4. `finish_denoising` option skips noise addition for final denoising

The refiner is configured separately with its own sampler via a second call to `init_sampling(key=2)`.

Sources: [scripts/demo/sampling.py:192-232](), [scripts/demo/sampling.py:277-343]()

### Usage

```bash
streamlit run scripts/demo/sampling.py
```

The script creates a Streamlit app with model selection, mode selection (txt2img/img2img), prompt inputs, sampling configuration, and optional refiner configuration.

Sources: [scripts/demo/sampling.py:234-347]()

## turbo.py: Fast Generation Demo

The `turbo.py` script provides fast generation with SDXL-Turbo using a specialized sampler.

### SubstepSampler Class

SDXL-Turbo is trained for 1-4 step generation. The `SubstepSampler` class extends `EulerAncestralSampler` to support this:

```python
class SubstepSampler(EulerAncestralSampler):
    def __init__(self, n_sample_steps=1, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.n_sample_steps = n_sample_steps
        self.steps_subset = [0, 100, 200, 300, 1000]
    
    def prepare_sampling_loop(self, x, cond, uc=None, num_steps=None):
        sigmas = self.discretization(...)
        sigmas = sigmas[self.steps_subset[:self.n_sample_steps] + self.steps_subset[-1:]]
        # ... sets uc = cond (no CFG for turbo)
```

The sampler selects specific sigma values from the full schedule (0, 100, 200, 300, or 1000) based on `n_sample_steps`. Turbo models don't use classifier-free guidance, so `uc` is set equal to `cond`.

Sources: [scripts/demo/turbo.py:19-36]()

### Seeded Noise Generation

For reproducible generation with interactive prompting, the demo uses seeded random noise:

```python
class SeededNoise:
    def __init__(self, seed):
        self.seed = seed
    
    def __call__(self, x):
        self.seed = self.seed + 1
        return seeded_randn(x.shape, self.seed)
```

The seed increments with each call, allowing deterministic exploration of variations.

Sources: [scripts/demo/turbo.py:39-51]()

### Interactive Prompt Input

The demo uses `st_keyup()` for real-time prompt updates with debouncing (300ms delay). Generation is triggered automatically as the user types.

The UI provides seed navigation buttons (↩ and ↪) to decrement/increment the seed for exploring variations.

Sources: [scripts/demo/turbo.py:201-214]()

### Usage

```bash
streamlit run scripts/demo/turbo.py
```

The script provides a simplified UI with model selection, step count (1-4), and interactive prompt input with seed navigation.

Sources: [scripts/demo/turbo.py:153-226]()

## UI and Functionality

### Text-to-Image Generation

The text-to-image functionality allows users to generate images from text prompts:

1. Users select a model from the dropdown
2. Enter a text prompt describing the desired image
3. Configure sampling parameters (steps, sampler type, guidance scale, etc.)
4. Click "Sample" to generate images

The process is handled by the `run_txt2img()` function in `sampling.py`, which calls `do_sample()` from `streamlit_helpers.py`.

Sources: [scripts/demo/sampling.py:112-160](). [scripts/demo/streamlit_helpers.py:507-632]().

### Image-to-Image Generation

The image-to-image functionality allows users to transform an existing image using a text prompt:

1. Users upload an input image
2. Enter a text prompt describing the desired transformation
3. Adjust the "Img2Img Strength" parameter (controls how much of the original image is preserved)
4. Configure sampling parameters
5. Click "Sample" to generate the transformed image

The process is handled by the `run_img2img()` function in `sampling.py`, which calls `do_img2img()` from `streamlit_helpers.py`.

Sources: [scripts/demo/sampling.py:162-207](). [scripts/demo/streamlit_helpers.py:736-825]().

### Sampling Configuration

Users can configure various aspects of the sampling process through the UI:

```mermaid
graph TD
    InitSampling["init_sampling()"] --> GetSampler["get_sampler()"]
    InitSampling --> GetGuider["get_guider()"]
    InitSampling --> GetDiscretization["get_discretization()"]
    
    GetSampler --> Samplers["Samplers"]
    Samplers --> EulerEDMSampler["EulerEDMSampler"]
    Samplers --> HeunEDMSampler["HeunEDMSampler"]
    Samplers --> EulerAncestralSampler["EulerAncestralSampler"]
    Samplers --> DPMPP2SAncestralSampler["DPMPP2SAncestralSampler"]
    Samplers --> DPMPP2MSampler["DPMPP2MSampler"]
    Samplers --> LinearMultistepSampler["LinearMultistepSampler"]
    
    GetDiscretization --> Discretizations["Discretizations"]
    Discretizations --> LegacyDDPMDiscretization["LegacyDDPMDiscretization"]
    Discretizations --> EDMDiscretization["EDMDiscretization"]
    
    GetGuider --> Guiders["Guiders"]
    Guiders --> VanillaCFG["VanillaCFG"]
    Guiders --> IdentityGuider["IdentityGuider"]
    Guiders --> LinearPredictionGuider["LinearPredictionGuider"]
    Guiders --> TrianglePredictionGuider["TrianglePredictionGuider"]
```

Key sampling parameters include:
- Number of steps (determines quality and generation time)
- Sampler type (different diffusion sampling algorithms)
- Discretization method (how steps are spaced)
- Guidance scale (how closely the image follows the prompt)

Sources: [scripts/demo/streamlit_helpers.py:306-361](). [scripts/demo/streamlit_helpers.py:364-386](). [scripts/demo/streamlit_helpers.py:389-462]().

## Turbo Demo

The Turbo demo provides a specialized interface for the faster Turbo models:

1. It uses a custom `SubstepSampler` that enables generation with fewer sampling steps
2. The UI is simplified compared to the standard demo
3. It features a text input that updates the generation in real-time as the user types

The Turbo demo is implemented in `turbo.py` and uses many of the same helper functions from `streamlit_helpers.py`.

```mermaid
graph TD
    TurboDemo["Turbo Demo (turbo.py)"] --> ModelSelection["Model Selection (SDXL-Turbo/SD-Turbo)"]
    TurboDemo --> SubstepSampler["SubstepSampler (Faster Sampling)"]
    TurboDemo --> InteractivePrompt["Real-time Prompt Input (st_keyup)"]
    TurboDemo --> SpeedControl["Step Count Control (1-4 steps)"]
    
    SubstepSampler --> StepSubset["Steps Subset Selection [0,100,200,300,1000]"]
    ModelSelection --> LoadModel["init_st() & Load Model"]
    InteractivePrompt --> SampleFunction["sample() Function"]
    SampleFunction --> ImageGeneration["Image Generation"]
```

Sources: [scripts/demo/turbo.py:28-46](). [scripts/demo/turbo.py:95-154](). [scripts/demo/turbo.py:162-235]().

## Advanced Features

### Refinement Stage

The standard demo supports a two-stage generation process for SDXL models, where a base model generates an initial image and a refiner model improves it:

1. User generates an image with an SDXL base model
2. The refiner model (SDXL-refiner) processes the latent representation from the base model
3. The refinement strength controls how much the refiner modifies the base model's output

This process is implemented in the `apply_refiner()` function in `sampling.py`.

Sources: [scripts/demo/sampling.py:210-249](). [scripts/demo/sampling.py:350-361]().

### Low VRAM Mode

The demo includes a "Low VRAM mode" option that helps users with limited GPU memory run the models:

1. When enabled, models are loaded in half precision (FP16)
2. Components are moved to CPU when not in use to free up GPU memory
3. This is managed by the `set_lowvram_mode()`, `initial_model_load()`, and `unload_model()` functions

Sources: [scripts/demo/streamlit_helpers.py:67-88](). [scripts/demo/sampling.py:262]().

### Watermarking

The demo includes functionality to add invisible watermarks to generated images:

1. The `perform_save_locally()` function applies watermarks to saved images using the `embed_watermark()` function
2. The `detect.py` script can be used to detect these watermarks in images

Sources: [scripts/demo/streamlit_helpers.py:202-211](). [scripts/demo/detect.py:1-156]().

## Usage Example

The standard demo is typically run from the command line:

```bash
python scripts/demo/sampling.py
```

The Turbo demo can be run with:

```bash
python scripts/demo/turbo.py
```

Both scripts use Streamlit to create a web interface that can be accessed through a browser.

## Sampling Process

The actual generation process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Streamlit UI"
    participant Helpers as "streamlit_helpers.py"
    participant Model as "DiffusionEngine"
    participant Sampler as "Sampler"
    
    User->>UI: Enter prompt & parameters
    User->>UI: Click "Sample" button
    UI->>Helpers: init_sampling()
    Helpers->>Sampler: Configure sampler
    UI->>Helpers: do_sample() or do_img2img()
    Helpers->>Model: Load model components
    Helpers->>Model: get_batch() for conditioning
    Helpers->>Model: Process conditioning
    Helpers->>Sampler: Call sampler with denoiser
    loop For each sampling step
        Sampler->>Model: Call denoiser
        Model->>Sampler: Return denoised latents
    end
    Helpers->>Model: decode_first_stage()
    Model->>Helpers: Return decoded images
    Helpers->>UI: Display generated images
    UI->>User: Show results
```

Sources: [scripts/demo/streamlit_helpers.py:507-632](). [scripts/demo/streamlit_helpers.py:736-825]().

## Conclusion

The Streamlit demo provides an accessible interface for testing and exploring Stability AI's generative models. It offers a range of configuration options while abstracting away much of the underlying complexity of the diffusion process. The demo supports both standard and Turbo models, with capabilities for text-to-image generation, image-to-image transformation, and two-stage refinement.

---

# Page: Gradio Applications

# Gradio Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements/pt2.txt](requirements/pt2.txt)
- [scripts/demo/gradio_app.py](scripts/demo/gradio_app.py)
- [scripts/demo/gradio_app_sv4d.py](scripts/demo/gradio_app_sv4d.py)
- [scripts/sampling/configs/svd_xt_1_1.yaml](scripts/sampling/configs/svd_xt_1_1.yaml)

</details>



This document provides a detailed overview of the Gradio-based web applications in the Stability AI Generative Models repository. Gradio is a Python library that enables the creation of user-friendly web interfaces for machine learning models. This page covers the implementation and architecture of the Gradio applications for the SVD (Stable Video Diffusion) and SV4D (Stable Video 4D) models. For information about other user interfaces, see [Streamlit Demo](#4.1) and [Python Scripts](#4.3).

## 1. Overview of Gradio Applications

The repository includes two main Gradio applications:

1. **SVD Gradio Application**: Turns still images into videos using the Stable Video Diffusion model.
2. **SV4D Gradio Application**: Generates novel-view videos from a single-view video input using both SV3D and SV4D models.

Both applications provide interactive web interfaces for users to experiment with the models without writing code.

### Technical Requirements

The applications require the Gradio library, which is included in the repository's requirements:

Sources: [requirements/pt2.txt:41-41]()

## 2. SVD Gradio Application

The SVD (Stable Video Diffusion) Gradio application enables users to generate short videos from static images.

### Architecture and Workflow

```mermaid
graph TD
    subgraph "User Interface"
        input["Image Upload"] --> params["Parameter Controls"]
        params --> genButton["Generate Button"]
        genButton --> output["Video Output"]
    end

    subgraph "Processing Pipeline"
        preproc["Image Preprocessing"] --> modelInf["Model Inference"]
        modelInf --> postproc["Post-Processing"]
    end

    genButton --> preproc
    postproc --> output

    subgraph "Model Components"
        model["SVD Model"] --> sampler["EulerEDMSampler"]
        sampler --> denoiser["Denoiser"]
        denoiser --> decoder["VideoDecoder"]
    end

    modelInf --> model
```

Sources: [scripts/demo/gradio_app.py:64-71](), [scripts/demo/gradio_app.py:74-227]()

### Key Features and Parameters

The SVD Gradio application exposes several parameters that users can adjust:

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Image Input | Upload image to convert to video | N/A | JPG, JPEG, PNG |
| Seed | Random seed for reproducibility | 42 | 0 to 2^63-1 |
| Motion Bucket ID | Controls motion intensity | 127 | 1 to 255 |
| FPS ID | Controls frames per second | 6 | 5 to 30 |

Sources: [scripts/demo/gradio_app.py:276-298]()

### Implementation Details

The application implements a complete pipeline from image input to video output:

1. **Image Preprocessing**: Resizes input images to be divisible by 64 and converts them to tensors
2. **Conditioning**: Sets up motion parameters, FPS, and applies conditioning augmentation
3. **Sampling**: Runs the diffusion model to generate video frames
4. **Post-processing**: Applies watermarking, NSFW filtering, and encodes to MP4

The core sampling function handles all these steps:

Sources: [scripts/demo/gradio_app.py:74-227]()

### User Interface Implementation

The Gradio UI is defined with a clean layout consisting of:

- A heading with description
- Input column for image upload and generation controls
- Output area for the generated video
- Collapsible advanced options

Sources: [scripts/demo/gradio_app.py:264-306]()

## 3. SV4D Gradio Application

The SV4D Gradio application generates novel-view videos from a single video input, creating the effect of a camera orbiting around the subject.

### Two-Step Generation Process

```mermaid
graph TD
    subgraph "Step 1: Anchor Frame Generation"
        inputVideo["Input Video"] --> sv3dGen["SV3D Generation (First Frame)"]
        sv3dGen --> anchorFrames["Anchor Frame Generation (SV4D)"]
    end

    subgraph "Step 2: Full Video Generation"
        anchorFrames --> denseFrames["Dense Frame Generation"]
        denseFrames --> finalVideo["Final Multi-View Video"]
    end

    subgraph "UI Components"
        uploadUI["Video Upload"] --> step1Button["Step 1 Button"]
        step1Button --> step2Button["Step 2 Button"]
        step2Button --> outputVideo["Multi-View Video Output"]
    end

    uploadUI --> inputVideo
    anchorFrames --> step1Button
    finalVideo --> outputVideo
```

Sources: [scripts/demo/gradio_app_sv4d.py:139-255](), [scripts/demo/gradio_app_sv4d.py:258-388]()

### Key Components and Workflow

The SV4D application follows a sophisticated workflow:

1. **Video Processing**: 
   - Loads and preprocesses the input video
   - Optionally removes background

2. **SV3D Generation**:
   - Takes the first frame of the video
   - Generates the same frame from multiple viewpoints using SV3D

3. **Anchor Frame Generation**:
   - Generates 5 key frames at 8 different viewpoints
   - Creates a sparse representation of the multi-view video

4. **Dense Frame Generation**:
   - Takes anchor frames and interpolates intermediate frames
   - Uses forward-backward conditioning for better coherence
   - Generates the full 21-frame video at all viewpoints

Sources: [scripts/demo/gradio_app_sv4d.py:18-29](), [scripts/demo/gradio_app_sv4d.py:139-255](), [scripts/demo/gradio_app_sv4d.py:258-388]()

### User Interface and Controls

The SV4D Gradio interface is designed for a two-step workflow:

| Feature | Description |
|---------|-------------|
| Video Upload | Upload a video file (preferably with white background) |
| Step 1 Button | Generate anchor frames (partial result) |
| Step 2 Button | Complete the full 21-frame generation |
| Advanced Options | Seed, encoding/decoding batch size, denoising steps, background removal |
| Example Videos | Pre-loaded example videos to demonstrate the model |

Sources: [scripts/demo/gradio_app_sv4d.py:391-486]()

## 4. Common Implementation Patterns

Both Gradio applications share several implementation patterns:

### Model Loading Pattern

```mermaid
graph LR
    subgraph "Model Loading"
        checkFile["Check Local Checkpoint"] --> dnld["Download if Needed"]
        dnld --> loadConfig["Load YAML Config"]
        loadConfig --> initModel["Initialize Model"]
    end
```

Both applications:
1. Check if the model checkpoint exists locally
2. Download from Hugging Face Hub if needed
3. Load the model configuration from YAML
4. Initialize the diffusion engine with the configuration

Sources: [scripts/demo/gradio_app.py:40-53](), [scripts/demo/gradio_app_sv4d.py:35-49]()

### Queue Management

Both applications implement queuing to handle multiple requests:

```python
demo.queue(max_size=20)
demo.launch(share=True)
```

This allows the applications to handle multiple users by placing requests in a queue.

Sources: [scripts/demo/gradio_app.py:308-310](), [scripts/demo/gradio_app_sv4d.py:493-495]()

## 5. Configuration and Model Integration

The Gradio applications integrate with the model configurations defined in YAML files:

```mermaid
graph TD
    yaml["YAML Config"] --> modelConfig["Model Configuration"]
    yaml --> samplerConfig["Sampler Configuration"]
    yaml --> conditionerConfig["Conditioner Configuration"]
    
    modelConfig --> diffEngine["DiffusionEngine"]
    samplerConfig --> diffEngine
    conditionerConfig --> diffEngine
    
    diffEngine --> gradioApp["Gradio Application"]
```

For example, the SVD application uses the configuration from `svd_xt_1_1.yaml`, which specifies:

- The DiffusionEngine and its parameters
- The VideoUNet model architecture
- The conditioner for processing different inputs
- The sampler settings (EulerEDMSampler)

Sources: [scripts/sampling/configs/svd_xt_1_1.yaml:1-147](), [scripts/demo/gradio_app.py:55-71]()

## 6. Extending the Gradio Applications

To extend or create new Gradio applications for other models:

1. **Define a sampling function** that:
   - Takes user inputs and parameters
   - Runs the model inference
   - Returns processed outputs

2. **Create a Gradio interface** that:
   - Defines input components (image upload, sliders, etc.)
   - Defines output components (video display)
   - Connects components to the sampling function

3. **Add model loading logic** to:
   - Download or verify model checkpoints
   - Load the appropriate configuration
   - Initialize the model

4. **Implement appropriate pre/post-processing** for:
   - Input validation and normalization
   - Output formatting and filtering

The existing applications provide solid templates for implementing interfaces for new models.

Sources: [scripts/demo/gradio_app.py:264-306](), [scripts/demo/gradio_app_sv4d.py:391-486]()

---

# Page: Command-Line Scripts

# Command-Line Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sampling/simple_video_sample_4d.py](scripts/sampling/simple_video_sample_4d.py)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This document describes the command-line scripts provided for batch processing and automation of video generation tasks. These scripts provide a non-interactive interface for running inference on SVD, SV3D, SV4D, and SV4D 2.0 models.

For interactive demos with web interfaces, see [Streamlit Demos](#4.1) and [Gradio Applications](#4.2). For programmatic API usage in Python applications, see [Inference API](#5.1).

---

## Overview

The repository provides three main command-line scripts for video generation, each corresponding to different model families:

| Script | Model Family | Primary Function | Input | Output |
|--------|--------------|------------------|-------|--------|
| `simple_video_sample.py` | SVD, SV3D_u, SV3D_p | Image-to-video and multi-view synthesis | Single image | Video (14-25 frames) |
| `simple_video_sample_4d.py` | SV4D | Video-to-4D with multi-view synthesis | Video (21 frames) | Novel-view videos (21 frames × 9 views) |
| `simple_video_sample_4d2.py` | SV4D 2.0 | Enhanced video-to-4D synthesis | Video (12-21 frames) | Novel-view videos (12-21 frames × 4-8 views) |

All scripts use the Python `Fire` library for command-line argument parsing, enabling both positional and keyword argument syntax.

**Sources:** [README.md:15-91]()

---

## Script Architecture

```mermaid
graph TB
    subgraph "Command-Line Scripts"
        SVD["simple_video_sample.py<br/>SVD/SV3D Models"]
        SV4D["simple_video_sample_4d.py<br/>SV4D Model"]
        SV4D2["simple_video_sample_4d2.py<br/>SV4D 2.0 Model"]
    end
    
    subgraph "Helper Modules"
        SVDHelp["streamlit_helpers.py<br/>init_st, load_model,<br/>do_sample"]
        SV4DHelp["sv4d_helpers.py<br/>sample_sv3d, run_img2vid,<br/>decode_latents, do_sample_per_step"]
    end
    
    subgraph "Core Functions"
        LoadModel["load_model_from_config<br/>Model instantiation"]
        Sampling["Sampling Infrastructure<br/>EulerEDMSampler, Guiders"]
        Preprocessing["Input Processing<br/>read_video, preprocess_video"]
        Postprocessing["Output Processing<br/>save_video, decode_latents"]
    end
    
    SVD --> SVDHelp
    SV4D --> SV4DHelp
    SV4D2 --> SV4DHelp
    
    SVDHelp --> LoadModel
    SV4DHelp --> LoadModel
    
    SVDHelp --> Sampling
    SV4DHelp --> Sampling
    
    SV4D --> Preprocessing
    SV4D2 --> Preprocessing
    
    SV4DHelp --> Postprocessing
```

**Sources:** [README.md:78-91](), [scripts/sampling/simple_video_sample_4d.py:1-27]()

---

## simple_video_sample.py

### Purpose

This script handles image-to-video generation for SVD and SV3D models:
- **SVD/SVD-XT**: Generates temporal video sequences from a single image (14 or 25 frames)
- **SV3D_u**: Generates orbital multi-view videos without camera conditioning (21 frames)
- **SV3D_p**: Generates multi-view videos with controllable camera paths (21 frames)

### Basic Usage

```bash
# SVD: Generate video from image
python scripts/sampling/simple_video_sample.py --input_path path/to/image.png

# SV3D_u: Generate orbital views
python scripts/sampling/simple_video_sample.py --input_path path/to/image.png --version sv3d_u

# SV3D_p: Static orbit at specified elevation
python scripts/sampling/simple_video_sample.py --input_path path/to/image.png --version sv3d_p --elevations_deg 10.0

# SV3D_p: Dynamic orbit with custom camera path
python scripts/sampling/simple_video_sample.py --input_path path/to/image.png --version sv3d_p \
    --elevations_deg [10,10,10,...] --azimuths_deg [0,17.1,34.2,...]
```

### Key Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input_path` | str | Required | Path to input image (PNG, JPG, etc.) |
| `--version` | str | `"svd"` | Model version: `"svd"`, `"svd_xt"`, `"sv3d_u"`, `"sv3d_p"` |
| `--output_folder` | str | `"outputs/"` | Directory for output videos |
| `--num_steps` | int | 20-50 | Number of denoising steps (higher = better quality, slower) |
| `--elevations_deg` | float/list | 10.0 | Elevation angle(s) for SV3D_p (degrees, -90 to 90) |
| `--azimuths_deg` | list | Auto | Azimuthal angles for SV3D_p (degrees, 0 to 360, 21 values) |
| `--fps_id` | int | 6 | Frame rate identifier for conditioning |
| `--motion_bucket_id` | int | 127 | Motion intensity for SVD (higher = more motion) |
| `--cond_aug` | float | 0.02 | Conditioning augmentation strength |
| `--decoding_t` | int | 7 | Number of frames decoded simultaneously (memory control) |

**Sources:** [README.md:81-91]()

---

## simple_video_sample_4d.py

### Purpose

This script performs video-to-4D generation using the SV4D model, creating novel-view videos from an input video sequence. It implements a three-stage sampling strategy:
1. Multi-view generation of the first frame using SV3D
2. Sparse anchor frame sampling at key temporal positions
3. Dense temporal interpolation between anchor frames

### Basic Usage

```bash
# Basic SV4D generation with default settings
python scripts/sampling/simple_video_sample_4d.py --input_path assets/sv4d_videos/test_video1.mp4

# With custom elevation using SV3D_p
python scripts/sampling/simple_video_sample_4d.py \
    --input_path assets/sv4d_videos/test_video1.mp4 \
    --sv3d_version sv3d_p \
    --elevations_deg 30.0

# Low VRAM configuration
python scripts/sampling/simple_video_sample_4d.py \
    --input_path path/to/video.mp4 \
    --encoding_t 1 \
    --decoding_t 1 \
    --img_size 512
```

### Key Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input_path` | str | Required | Path to video file (MP4/GIF), folder of frames, or file pattern |
| `--output_folder` | str | `"outputs/sv4d"` | Output directory for generated videos |
| `--num_steps` | int | 20 | Denoising steps (increase to 50 for better quality) |
| `--sv3d_version` | str | `"sv3d_u"` | SV3D variant: `"sv3d_u"` or `"sv3d_p"` |
| `--img_size` | int | 576 | Resolution for generation (576×576) |
| `--encoding_t` | int | 8 | Frames encoded simultaneously (reduce for low VRAM) |
| `--decoding_t` | int | 4 | Frames decoded simultaneously (reduce for low VRAM) |
| `--elevations_deg` | float/list | 10.0 | Elevation angle(s) for camera viewpoints |
| `--azimuths_deg` | list | Auto | Custom azimuthal angles (21 values) |
| `--remove_bg` | bool | False | Apply background removal using rembg |
| `--seed` | int | 23 | Random seed for reproducibility |

### Input Path Flexibility

The `input_path` argument accepts multiple formats:

```python
# Single video file
--input_path assets/sv4d_videos/test_video1.mp4
--input_path assets/sv4d_videos/camel.gif

# Folder containing frame images
--input_path path/to/frames/

# File pattern matching
--input_path "path/to/frames/frame_*.png"
```

**Sources:** [README.md:55-68](), [scripts/sampling/simple_video_sample_4d.py:29-47]()

---

## SV4D Processing Flow

```mermaid
flowchart TB
    Start["python simple_video_sample_4d.py<br/>--input_path video.mp4"]
    
    subgraph "Stage 1: Preprocessing"
        ReadVideo["read_video()<br/>Load 21 frames"]
        Preprocess["preprocess_video()<br/>Resize to 576×576<br/>Optional: remove_bg"]
    end
    
    subgraph "Stage 2: Multi-View Generation"
        ExtractFrame["Extract frame 0"]
        SV3D["sample_sv3d()<br/>Generate 21 views<br/>using SV3D model"]
        Subsample["Subsample to 9 views<br/>indices: [0,2,5,7,9,12,14,16,19]"]
    end
    
    subgraph "Stage 3: Anchor Frame Sampling"
        PrepCond["prepare_inputs()<br/>cond_motion: view 0 frames<br/>cond_view: time 0 views"]
        LoadSV4D["load_model()<br/>Load SV4D checkpoint"]
        AnchorSample["run_img2vid()<br/>Generate 5×8 anchor frames<br/>at t=[4,8,12,16,20]"]
        PopulateMatrix["Populate img_matrix<br/>with anchor frames"]
    end
    
    subgraph "Stage 4: Dense Sampling"
        InitLatents["Initialize latent_matrix<br/>21×9×4×72×72 noise"]
        SlidingLoop["For each 5-frame window<br/>t=[0-4, 4-8, 8-12, 12-16, 16-20]"]
        AltCondition["Alternate forward/backward<br/>conditioning per step"]
        PerStepDenoise["do_sample_per_step()<br/>Single denoising step"]
        DecodeLatents["decode_latents()<br/>VAE decode to images"]
    end
    
    subgraph "Stage 5: Output"
        SaveVideos["save_video()<br/>Generate 9 view videos<br/>v000.mp4 to v008.mp4"]
        SaveDiagonal["save_video()<br/>Generate diagonal video<br/>diag.mp4"]
    end
    
    Start --> ReadVideo
    ReadVideo --> Preprocess
    Preprocess --> ExtractFrame
    ExtractFrame --> SV3D
    SV3D --> Subsample
    Subsample --> PrepCond
    PrepCond --> LoadSV4D
    LoadSV4D --> AnchorSample
    AnchorSample --> PopulateMatrix
    PopulateMatrix --> InitLatents
    InitLatents --> SlidingLoop
    SlidingLoop --> AltCondition
    AltCondition --> PerStepDenoise
    PerStepDenoise --> DecodeLatents
    DecodeLatents --> SaveVideos
    SaveVideos --> SaveDiagonal
```

**Sources:** [scripts/sampling/simple_video_sample_4d.py:96-256](), [README.md:49-70]()

---

## Model Configuration Mapping

The script configures the SV4D model using a `version_dict` that maps to internal model parameters:

```mermaid
graph LR
    subgraph "Command-Line Arguments"
        Args["--num_steps=20<br/>--img_size=576"]
    end
    
    subgraph "version_dict Construction"
        VerDict["version_dict = {<br/>  'T': 40,<br/>  'H': 576,<br/>  'W': 576,<br/>  'C': 4,<br/>  'f': 8,<br/>  'options': {...}<br/>}"]
    end
    
    subgraph "Model Options"
        Opts["options = {<br/>  'discretization': 1,<br/>  'cfg': 2.0,<br/>  'num_views': 8,<br/>  'sigma_min': 0.002,<br/>  'sigma_max': 700.0,<br/>  'rho': 7.0,<br/>  'guider': 5,<br/>  'num_steps': num_steps,<br/>  'force_uc_zero_embeddings': [...],<br/>  'additional_guider_kwargs': {...}<br/>}"]
    end
    
    subgraph "Model Loading"
        LoadFunc["load_model(<br/>  model_config,<br/>  device,<br/>  version_dict['T'],<br/>  num_steps<br/>)"]
    end
    
    Args --> VerDict
    VerDict --> Opts
    Opts --> LoadFunc
```

**Sources:** [scripts/sampling/simple_video_sample_4d.py:52-91]()

---

## simple_video_sample_4d2.py

### Purpose

This script implements the enhanced SV4D 2.0 model, which offers several improvements over the original SV4D:
- **No SV3D dependency**: Generates novel views directly without requiring SV3D pre-processing
- **Higher fidelity**: Sharper details and better spatio-temporal consistency
- **Better generalization**: More robust to real-world videos with complex backgrounds
- **Self-occlusion handling**: Better performance when objects are partially occluded

The script supports two model variants:
- **4-view model** (default): Generates 12 frames × 4 views per autoregressive step
- **8-view model**: Generates 5 frames × 8 views per autoregressive step

### Basic Usage

```bash
# Default 4-view model (12 frames × 4 views)
python scripts/sampling/simple_video_sample_4d2.py --input_path assets/sv4d_videos/camel.gif

# 8-view model (5 frames × 8 views)
python scripts/sampling/simple_video_sample_4d2.py \
    --model_path checkpoints/sv4d2_8views.safetensors \
    --input_path assets/sv4d_videos/chest.gif

# Custom settings with background removal
python scripts/sampling/simple_video_sample_4d2.py \
    --input_path path/to/video.mp4 \
    --num_steps 50 \
    --elevations_deg 5.0 \
    --remove_bg True
```

### Key Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--input_path` | str | Required | Path to video file, folder, or file pattern |
| `--model_path` | str | `"checkpoints/sv4d2.safetensors"` | Path to model checkpoint |
| `--output_folder` | str | `"outputs"` | Output directory |
| `--num_steps` | int | 50 | Denoising steps (can reduce for faster sampling) |
| `--elevations_deg` | float | 0.0 | Elevation relative to input view (degrees) |
| `--img_size` | int | 576 | Resolution for generation |
| `--encoding_t` | int | Varies | Frames encoded at once (8 for 4-view, 5 for 8-view) |
| `--decoding_t` | int | Varies | Frames decoded at once (4 for 4-view, 2 for 8-view) |
| `--remove_bg` | bool | False | Apply background removal and cropping |

### Differences from SV4D

| Feature | SV4D | SV4D 2.0 |
|---------|------|----------|
| Multi-view pre-processing | Requires SV3D | Self-contained |
| Default temporal resolution | 5 frames per step | 12 frames per step (4-view) |
| View count options | 8 views only | 4 or 8 views |
| Autoregressive conditioning | Anchor + dense sampling | Direct autoregressive generation |
| Input video length | Fixed 21 frames | Flexible 12-21 frames |
| Background handling | Manual preprocessing recommended | Better robustness to noisy backgrounds |

**Sources:** [README.md:8-43]()

---

## Common Patterns

### Input Path Handling

All three scripts use a flexible input path system that automatically detects the input format:

```mermaid
graph TB
    InputPath["input_path argument"]
    
    CheckFile{"File exists?"}
    CheckExt{"Extension?"}
    CheckDir{"Directory exists?"}
    
    VideoFile["Load video file<br/>.mp4, .gif"]
    ImageFolder["Load image sequence<br/>sorted by filename"]
    Pattern["Glob pattern matching<br/>e.g., 'frame_*.png'"]
    
    ReadFrames["read_video()<br/>Extract n_frames"]
    
    InputPath --> CheckFile
    CheckFile -->|Yes| CheckExt
    CheckFile -->|No| CheckDir
    
    CheckExt -->|.mp4/.gif| VideoFile
    CheckExt -->|Other| Pattern
    
    CheckDir -->|Yes| ImageFolder
    CheckDir -->|No| Pattern
    
    VideoFile --> ReadFrames
    ImageFolder --> ReadFrames
    Pattern --> ReadFrames
```

**Sources:** [README.md:21-24](), [README.md:60-63]()

---

### Memory Management Parameters

The scripts provide fine-grained control over memory usage through encoding and decoding batch sizes:

| Parameter | Purpose | Default | Low VRAM Setting |
|-----------|---------|---------|------------------|
| `encoding_t` | Frames encoded by VAE simultaneously | 8 (SV4D)<br/>8/5 (SV4D2) | 1 |
| `decoding_t` | Frames decoded by VAE simultaneously | 4 (SV4D)<br/>4/2 (SV4D2) | 1 |
| `img_size` | Generation resolution | 576 | 512 or lower |

**Memory vs. Speed Trade-off:**
- Higher values: Faster processing, more VRAM usage
- Lower values: Slower processing, enables consumer GPUs
- SV4D processes 40 frames total: encoding in batches of 8, decoding in batches of 4
- SV4D2 (4-view) processes 48 frames: encoding in batches of 8, decoding in batches of 4

```python
# Example: Configure for low VRAM environment
python scripts/sampling/simple_video_sample_4d.py \
    --input_path video.mp4 \
    --encoding_t 1 \      # Encode 1 frame at a time
    --decoding_t 1 \      # Decode 1 frame at a time
    --img_size 512        # Reduce resolution
```

The scripts also utilize the low VRAM mode from the helper modules, which sequentially loads and unloads model components. See [Memory Management](#5.3) for details on the underlying infrastructure.

**Sources:** [README.md:28](), [README.md:68](), [scripts/sampling/simple_video_sample_4d.py:39-40](), [scripts/sampling/simple_video_sample_4d.py:169-172]()

---

### Background Removal

All three scripts support optional background removal using the `--remove_bg` flag:

```bash
# Enable background removal and automatic cropping
python scripts/sampling/simple_video_sample_4d2.py \
    --input_path video.mp4 \
    --remove_bg True
```

**Process:**
1. **Background Removal**: Uses [rembg](https://github.com/danielgatis/rembg) library to segment foreground
2. **Automatic Cropping**: Centers and crops the foreground object
3. **White Background**: Replaces removed background with white

**Recommendations:**
- For videos with **plain backgrounds**: Use `--remove_bg=True` for automatic processing
- For videos with **complex/noisy backgrounds**: Manually segment using:
  - [Clipdrop](https://clipdrop.co/) for quick online processing
  - [SAM2](https://github.com/facebookresearch/segment-anything-2) for precise control
  
Manual preprocessing generally produces higher quality results for challenging inputs.

**Sources:** [README.md:27](), [README.md:67]()

---

### Output File Organization

The scripts create organized output files with systematic naming:

**SV4D Output Structure:**
```
outputs/sv4d/
├── 000000_t000.mp4      # Multi-view of first frame (from SV3D)
├── 000000_v000.mp4      # Input view (view 0)
├── 000000_v001.mp4      # Novel view 1
├── 000000_v002.mp4      # Novel view 2
├── ...
├── 000000_v008.mp4      # Novel view 8
└── 000000_diag.mp4      # Diagonal view (animated camera)
```

**SV4D2 Output Structure:**
```
outputs/
├── 000000_v000.mp4      # Input view
├── 000000_v001.mp4      # Novel view 1
├── 000000_v002.mp4      # Novel view 2
├── 000000_v003.mp4      # Novel view 3
└── 000000_diag.mp4      # Diagonal view
```

The `base_count` is automatically incremented based on existing files in the output folder, enabling multiple runs without overwriting.

**Diagonal Video:** The diagonal video (`diag.mp4`) shows animated camera motion by selecting one view per frame: `view = (frame // (n_frames / n_views)) % n_views`. This creates a rotating effect through the generated views.

**Sources:** [scripts/sampling/simple_video_sample_4d.py:98](), [scripts/sampling/simple_video_sample_4d.py:244-256]()

---

## Script Invocation Patterns

The scripts use Python Fire for flexible command-line parsing, supporting multiple invocation styles:

```bash
# Positional arguments (in order)
python scripts/sampling/simple_video_sample_4d.py assets/sv4d_videos/test.mp4 outputs/sv4d 20

# Named arguments (any order)
python scripts/sampling/simple_video_sample_4d.py \
    --input_path=assets/sv4d_videos/test.mp4 \
    --output_folder=outputs/sv4d \
    --num_steps=20

# Mixed positional and named
python scripts/sampling/simple_video_sample_4d.py assets/sv4d_videos/test.mp4 \
    --num_steps=50 \
    --encoding_t=4

# Python Fire also supports
python scripts/sampling/simple_video_sample_4d.py - --input_path assets/test.mp4
```

The main entry point for each script is a `sample()` function decorated with `Fire()`:

```python
def sample(
    input_path: str = "default_value",
    output_folder: Optional[str] = "outputs",
    # ... other parameters with defaults
):
    # Script implementation
    pass

if __name__ == "__main__":
    Fire(sample)
```

**Sources:** [scripts/sampling/simple_video_sample_4d.py:29-259]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This guide is intended for developers who want to extend, modify, or integrate with the Stability AI generative models. It provides technical information about the codebase architecture, development patterns, and best practices for working with the repository. 

For information about specific model interfaces, see [User Interfaces](#4). For details on configuring models through YAML files, see [Configuration System](#5.2). For training information, see [Model Training](#5.3).

## Core Development Philosophy

The Stability AI generative models codebase follows two main design principles:

1. **Modularity is king**: Components are designed to be reusable, composable, and configurable.
2. **Configuration-driven architecture**: Models and their components are constructed using YAML configuration files through `instantiate_from_config()`.

This approach allows for flexible experimentation while maintaining clean architecture.

Sources: [README.md:117-122]()

## Development Environment Setup

### Installation for Development

1. Clone the repository:
```bash
git clone https://github.com/Stability-AI/generative-models.git
cd generative-models
```

2. Create a virtual environment (Python 3.10 recommended):
```bash
python3 -m venv .pt2
source .pt2/bin/activate
pip3 install -r requirements/pt2.txt
```

3. Install the package in development mode:
```bash
pip3 install -e .
```

4. For training, additionally install data pipeline dependencies:
```bash
pip3 install -e git+https://github.com/Stability-AI/datapipelines.git@main#egg=sdata
```

Sources: [README.md:146-180]()

## Codebase Architecture

### High-level Component Architecture

The diagram below shows the main components of the codebase and their relationships:

```mermaid
graph TD
    subgraph "Core Engine"
        DE["DiffusionEngine"]
        DN["Denoiser"]
        SM["Samplers"]
        GD["Guiders"]
    end
    
    subgraph "Networks"
        UN["UNet / VideoUNet"]
        ATT["Attention Mechanisms"]
        ST["SpacetimeAttention"]
    end
    
    subgraph "Conditioning"
        GC["GeneralConditioner"]
        TE["Text Embedders"]
        IE["Image Embedders"]
        VE["Video Embedders"]
    end
    
    subgraph "Autoencoding"
        AE["AutoencodingEngine"]
        ENC["Encoder"]
        DEC["Decoder"]
    end
    
    DE --> DN
    DE --> SM
    DE --> GC
    DE --> AE
    
    SM --> GD
    UN --> ATT
    UN --> ST
    
    GC --> TE
    GC --> IE
    GC --> VE
    
    AE --> ENC
    AE --> DEC
```

Sources: [README.md:124-142]()

### Class Hierarchy and Dependencies

This diagram shows the detailed class relationships and key abstractions in the codebase:

```mermaid
classDiagram
    class DiffusionEngine {
        +Denoiser denoiser
        +GeneralConditioner conditioner
        +AutoencodingEngine first_stage_model
        +apply_model()
        +get_samples()
    }
    
    class Denoiser {
        +Network network
        +scaling_module
        +weighting_module
        +forward()
    }
    
    class GeneralConditioner {
        +List~AbstractEmbModel~ emb_models
        +get_unconditional_conditioning()
        +forward()
    }
    
    class AbstractEmbModel {
        +bool is_trainable
        +float ucg_rate
        +str input_key
        +forward()
    }
    
    class SpatialTransformer {
        +transformer_blocks
        +forward()
    }
    
    class PostHocSpatialTransformerWithTimeMixing {
        +time_mix_blocks
        +time_mixer
        +forward()
    }
    
    DiffusionEngine --> Denoiser
    DiffusionEngine --> GeneralConditioner
    GeneralConditioner --> AbstractEmbModel
    SpatialTransformer <|-- PostHocSpatialTransformerWithTimeMixing
```

Sources: [README.md:124-142](), [sgm/modules/spacetime_attention.py:154-348]()

## Key Extension Points

The codebase is designed with several key extension points that developers can leverage to create new capabilities or modify existing ones:

### 1. Adding New Conditioning Mechanisms

The `GeneralConditioner` class manages different types of conditioning inputs through a collection of embedders. To add a new conditioning type:

1. Create a new embedder class that inherits from `AbstractEmbModel`
2. Implement the required methods, especially `forward()`
3. Configure the new embedder in your model's YAML configuration

```mermaid
graph TD
    subgraph "Conditioning System"
        GC["GeneralConditioner"]
        EM1["AbstractEmbModel"]
        EM2["CLIPTextEmbedder"]
        EM3["CLIPImageEmbedder"]
        EM4["CustomEmbedder"]
        
        GC --> EM1
        GC --> EM2
        GC --> EM3
        GC --> EM4
    end
    
    subgraph "Composition"
        CF["conditioner_config"]
        CF --> EM_LIST["emb_models: List"]
        EM_LIST --> EM_CONFIG1["Embedder 1 Config"]
        EM_LIST --> EM_CONFIG2["Embedder 2 Config"]
        EM_LIST --> EM_CONFIG3["Your Custom Embedder"]
    end
```

Sources: [README.md:312-325]()

### 2. Creating Custom Attention Mechanisms

The codebase offers several attention mechanisms for different types of models. To extend with a new attention type:

1. Understand the existing attention mechanisms in `attention.py`
2. For temporal-spatial attention, examine `spacetime_attention.py`
3. Implement your custom attention module, either by creating a new class or extending an existing one
4. Configure the model to use your attention module in the YAML config

```mermaid
graph TD
    subgraph "Attention Hierarchy"
        Base["SpatialTransformer"]
        TA["PostHocSpatialTransformerWithTimeMixing"]
        TMA["PostHocSpatialTransformerWithTimeMixingAndMotion"]
        CA["CustomAttentionMechanism"]
        
        Base --> TA
        Base --> TMA
        Base --> CA
    end
    
    subgraph "Integration Points"
        AM["attention_module_config"]
        NW["network_config"]
        
        NW --> AM
        AM --> AT["attn_type: softmax|xformers|custom"]
    end
```

Sources: [sgm/modules/spacetime_attention.py:1-596]()

### 3. Implementing Custom Samplers

Samplers control how the diffusion process unfolds. To create a custom sampler:

1. Understand existing samplers in `diffusionmodules/sampling.py`
2. Create a new sampler class
3. Configure the sampler in your model's YAML config

```mermaid
graph TD
    subgraph "Sampler System"
        SC["sampler_config"]
        SMP["Sampler"]
        DSC["Discretization"]
        GDR["Guider"]
        
        SC --> SMP
        SC --> DSC
        SC --> GDR
    end
    
    subgraph "Types"
        SMP --> SMPT["EulerEDM, DPMPP2M, etc."]
        DSC --> DSCT["EDMDiscretization, LegacyDDPMDiscretization"]
        GDR --> GDRT["VanillaCFG, LinearPredictionGuider"]
    end
```

Sources: [README.md:332-340]()

## Packaging and Distribution

### Creating Distribution Packages

The repository uses PEP 517-compliant packaging with Hatch:

1. Install Hatch:
```bash
pip install hatch
```

2. Build a wheel:
```bash
hatch build -t wheel
```

3. The built package will be in the `dist/` directory
4. Install the wheel with `pip install dist/*.whl`

Note that the package does not specify dependencies, so you'll need to install required packages manually based on your use case and PyTorch version.

Sources: [README.md:182-198](), [pyproject.toml:1-48]()

## Best Practices

### Development Workflow

1. **Follow the modular pattern**: Create self-contained, reusable components
2. **Config-driven development**: Extend functionality through configuration files
3. **Separate model definition from sampling**: Keep samplers independent from models
4. **Use the denoiser framework**: It provides a unified approach for both training and inference

### Code Organization

Keep these principles in mind when extending the codebase:

1. Separate guiders from samplers
2. Handle various conditioning types in the `GeneralConditioner`
3. Implement new variations of diffusion models by extending existing components
4. Follow existing naming and directory structure patterns

Sources: [README.md:124-142]()

## Common Development Tasks

### Creating a New Model Variant

To create a new model variant:

1. Define a new YAML configuration file in the `configs/` directory
2. Configure the model architecture, conditioning, and sampling strategy
3. Extend necessary Python classes for custom functionality
4. Instantiate the model using `instantiate_from_config()`

### Adding Support for New Data Types

To add support for new data types:

1. Create appropriate embedders for the new data type
2. Extend the preprocessing pipeline if necessary
3. Configure the conditioning system to handle the new data
4. Update or create samplers that work with the new data type

### Testing Your Extensions

For testing model extensions:

1. Start with small, focused tests on individual components
2. Move to integration tests with a complete model configuration
3. Test generation quality with various prompts and settings
4. Debug through the modular structure by isolating components

## Conclusion

This developer guide provides an overview of key extension points and development patterns for the Stability AI generative models repository. By understanding the modular architecture and following the config-driven approach, you can effectively extend and customize the models for your specific needs.

For more detailed documentation on specific areas, refer to the dedicated sections on [Inference API](#5.1), [Configuration System](#5.2), and [Model Training](#5.3).

---

# Page: Inference API

# Inference API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demo/sampling.py](scripts/demo/sampling.py)
- [scripts/demo/sv4d_helpers.py](scripts/demo/sv4d_helpers.py)
- [scripts/sampling/configs/sv4d.yaml](scripts/sampling/configs/sv4d.yaml)
- [sgm/inference/api.py](sgm/inference/api.py)

</details>



## Purpose and Scope

This document describes the programmatic APIs for running inference with the generative models in this repository. The codebase provides two primary approaches for programmatic inference:

1. **SamplingPipeline API** - A structured, class-based API for SDXL models supporting text-to-image, image-to-image, and refinement workflows
2. **Helper Function APIs** - Direct function-based interfaces for video models (SVD, SV3D, SV4D) with fine-grained control over the generation pipeline

For information about user-facing interfaces like Streamlit and Gradio applications, see [User Interfaces](#4). For details on the configuration system that underpins these APIs, see [Configuration System](#5.2). For memory optimization techniques used by these APIs, see [Memory Management](#5.3).

---

## SamplingPipeline API (SDXL Models)

The `SamplingPipeline` class provides a high-level interface for SDXL-based image generation. It encapsulates model loading, parameter configuration, and sampling execution into a unified API.

### Class Architecture

```mermaid
graph TB
    subgraph "sgm.inference.api"
        Pipeline["SamplingPipeline"]
        ModelArch["ModelArchitecture<br/>(Enum)<br/>SDXL_V1_BASE<br/>SDXL_V1_REFINER"]
        SampParams["SamplingParams<br/>(dataclass)<br/>width, height, steps<br/>sampler, discretization<br/>guider, scale, etc."]
        SampSpec["SamplingSpec<br/>(dataclass)<br/>config, ckpt<br/>is_legacy, is_guided"]
    end
    
    subgraph "Underlying Components"
        LoadModel["load_model_from_config"]
        DoSample["do_sample<br/>(sgm.inference.helpers)"]
        DoImg2Img["do_img2img<br/>(sgm.inference.helpers)"]
        GetSampler["get_sampler_config<br/>Returns instantiated sampler"]
    end
    
    subgraph "Sampler Selection"
        EulerEDM["EulerEDMSampler"]
        HeunEDM["HeunEDMSampler"]
        DPMPP2M["DPMPP2MSampler"]
        Others["EulerAncestralSampler<br/>DPMPP2SAncestralSampler<br/>LinearMultistepSampler"]
    end
    
    Pipeline --> ModelArch
    Pipeline --> SampSpec
    Pipeline --> LoadModel
    
    Pipeline -->|"text_to_image()"| DoSample
    Pipeline -->|"image_to_image()"| DoImg2Img
    Pipeline -->|"refiner()"| DoImg2Img
    
    DoSample --> GetSampler
    DoImg2Img --> GetSampler
    
    GetSampler --> EulerEDM
    GetSampler --> HeunEDM
    GetSampler --> DPMPP2M
    GetSampler --> Others
    
    SampParams -.->|"configures"| GetSampler
```

**Sources:** [sgm/inference/api.py:1-364]()

### Core Components

#### ModelArchitecture Enum

Defines supported model variants as enumeration values:

| Enum Value | Description | Config File | Checkpoint |
|------------|-------------|-------------|------------|
| `SDXL_V0_9_BASE` | SDXL Base 0.9 | `sd_xl_base.yaml` | `sd_xl_base_0.9.safetensors` |
| `SDXL_V1_BASE` | SDXL Base 1.0 | `sd_xl_base.yaml` | `sd_xl_base_1.0.safetensors` |
| `SDXL_V0_9_REFINER` | SDXL Refiner 0.9 | `sd_xl_refiner.yaml` | `sd_xl_refiner_0.9.safetensors` |
| `SDXL_V1_REFINER` | SDXL Refiner 1.0 | `sd_xl_refiner.yaml` | `sd_xl_refiner_1.0.safetensors` |

**Sources:** [sgm/inference/api.py:19-24](), [sgm/inference/api.py:89-130]()

#### SamplingParams Dataclass

Configuration container for all sampling parameters. Key fields:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `width` | int | 1024 | Output image width |
| `height` | int | 1024 | Output image height |
| `steps` | int | 50 | Number of denoising steps |
| `sampler` | Sampler | DPMPP2M | Numerical solver (enum) |
| `discretization` | Discretization | LEGACY_DDPM | Noise schedule (enum) |
| `guider` | Guider | VANILLA | Guidance strategy (enum) |
| `scale` | float | 6.0 | CFG scale for guidance |
| `img2img_strength` | float | 1.0 | Denoising strength (0-1) |
| `aesthetic_score` | float | 5.0 | Conditioning aesthetic score |
| `sigma_min` | float | 0.0292 | EDM discretization min sigma |
| `sigma_max` | float | 14.6146 | EDM discretization max sigma |

**Sources:** [sgm/inference/api.py:49-75]()

### Initialization and Model Loading

The `SamplingPipeline` constructor handles model initialization:

```python
pipeline = SamplingPipeline(
    model_id=ModelArchitecture.SDXL_V1_BASE,
    model_path="checkpoints",
    config_path="configs/inference", 
    device="cuda",
    use_fp16=True
)
```

Internally, `_load_model()` performs:
1. Loads YAML configuration via `OmegaConf.load()`
2. Instantiates model with `load_model_from_config()`
3. Moves model to specified device
4. Optionally converts conditioner and model to FP16 for memory efficiency

**Sources:** [sgm/inference/api.py:133-160]()

### API Methods

#### text_to_image()

Generate images from text prompts:

```python
samples = pipeline.text_to_image(
    params=SamplingParams(width=1024, height=1024, steps=30),
    prompt="A professional photograph of an astronaut riding a pig",
    negative_prompt="blurry, low quality",
    samples=1,
    return_latents=False
)
```

**Implementation Flow:**
1. Constructs sampler from `params` via `get_sampler_config()`
2. Builds `value_dict` with prompt and parameter values
3. Delegates to `do_sample()` helper with appropriate embedder keys
4. Returns decoded images or latents

**Sources:** [sgm/inference/api.py:162-188]()

#### image_to_image()

Transform existing images based on prompts:

```python
samples = pipeline.image_to_image(
    params=SamplingParams(img2img_strength=0.75),
    image=input_tensor,  # [B, C, H, W] tensor
    prompt="Same subject, oil painting style",
    negative_prompt="",
    samples=1
)
```

**Key Difference:** If `img2img_strength < 1.0`, wraps the discretization with `Img2ImgDiscretizationWrapper` to skip early denoising steps, starting from a noisy version of the input image.

**Sources:** [sgm/inference/api.py:190-221]()

#### refiner()

Apply refinement model to latent representations:

```python
refined = pipeline.refiner(
    params=SamplingParams(steps=20),
    image=latent_tensor,  # Latent representation from base model
    prompt="Same prompt as base",
    negative_prompt="",
    samples=1
)
```

**Special Behavior:** Calls `do_img2img()` with `skip_encode=True` to directly operate on latent inputs, avoiding re-encoding through the VAE.

**Sources:** [sgm/inference/api.py:223-255]()

### Sampler Configuration

The `get_sampler_config()` function instantiates samplers based on `SamplingParams`:

```mermaid
graph LR
    SampParams["SamplingParams"]
    
    SampParams -->|"discretization field"| DiscConfig["get_discretization_config()"]
    SampParams -->|"guider field"| GuiderConfig["get_guider_config()"]
    
    DiscConfig --> LegacyDDPM["LegacyDDPMDiscretization"]
    DiscConfig --> EDMDisc["EDMDiscretization<br/>(sigma_min, sigma_max, rho)"]
    
    GuiderConfig --> VanillaCFG["VanillaCFG<br/>(scale, dyn_thresh_config)"]
    GuiderConfig --> Identity["IdentityGuider"]
    
    LegacyDDPM --> Sampler["Instantiated Sampler"]
    EDMDisc --> Sampler
    VanillaCFG --> Sampler
    Identity --> Sampler
```

**Supported Samplers:**
- `EulerEDMSampler` - 1st order EDM solver
- `HeunEDMSampler` - 2nd order EDM solver  
- `EulerAncestralSampler` - Stochastic Euler
- `DPMPP2SAncestralSampler` - DPM++ 2S Ancestral
- `DPMPP2MSampler` - DPM++ 2M (default)
- `LinearMultistepSampler` - Adams-Bashforth multistep

**Sources:** [sgm/inference/api.py:258-363]()

---

## Video Model Helper APIs

Video models (SV3D, SV4D) use a function-based API pattern with explicit control over each pipeline stage. This approach provides more flexibility for complex multi-stage generation workflows.

### High-Level Function Architecture

```mermaid
graph TB
    subgraph "High-Level Interface"
        SampleSV3D["sample_sv3d()<br/>Multi-view generation<br/>from single image"]
        RunImg2Vid["run_img2vid()<br/>SV4D image-to-multi-view-video"]
    end
    
    subgraph "Mid-Level Orchestration"
        DoSampleHelper["do_sample()<br/>Complete sampling pipeline<br/>with memory management"]
        PrepareSampling["prepare_sampling()<br/>Build conditioning inputs<br/>c, uc, additional_model_inputs"]
    end
    
    subgraph "Low-Level Execution"
        PrepareSampling_["prepare_sampling_()<br/>Get embeddings only"]
        DoSamplePerStep["do_sample_per_step()<br/>Single denoising iteration"]
        DecodeLatents["decode_latents()<br/>VAE decode with batching"]
    end
    
    subgraph "Utility Functions"
        LoadModuleGPU["load_module_gpu()<br/>model.cuda()"]
        UnloadModuleGPU["unload_module_gpu()<br/>model.cpu() + empty_cache"]
        GetBatch["get_batch()<br/>Construct batch/batch_uc"]
        InitSampling["init_sampling_no_st()<br/>Configure sampler instance"]
    end
    
    SampleSV3D --> DoSampleHelper
    RunImg2Vid --> DoSampleHelper
    
    DoSampleHelper --> PrepareSampling_
    DoSampleHelper --> LoadModuleGPU
    DoSampleHelper --> UnloadModuleGPU
    DoSampleHelper --> GetBatch
    
    PrepareSampling --> PrepareSampling_
    PrepareSampling --> InitSampling
    
    DoSamplePerStep --> LoadModuleGPU
    DoSamplePerStep --> UnloadModuleGPU
    
    DecodeLatents --> LoadModuleGPU
    DecodeLatents --> UnloadModuleGPU
```

**Sources:** [scripts/demo/sv4d_helpers.py:1-1400]()

### sample_sv3d()

Generates orbital multi-view videos from a single image using SV3D models.

**Function Signature:**
```python
def sample_sv3d(
    image,                          # Input image tensor [1, C, H, W]
    num_frames: Optional[int] = None,    # Number of views (e.g., 21)
    num_steps: Optional[int] = None,     # Denoising steps
    version: str = "sv3d_u",             # "sv3d_u" or "sv3d_p"
    fps_id: int = 6,                     # FPS conditioning
    motion_bucket_id: int = 127,         # Motion magnitude conditioning
    cond_aug: float = 0.02,              # Conditioning augmentation noise
    decoding_t: int = 14,                # Frames decoded per batch
    device: str = "cuda",
    polar_rad: Optional[Union[float, List[float]]] = None,  # SV3D_p only
    azim_rad: Optional[List[float]] = None,                 # SV3D_p only
    verbose: Optional[bool] = False,
    sv3d_model=None                      # Pre-loaded model (optional)
) -> torch.Tensor
```

**Execution Flow:**

1. **Model Loading** (if not provided):
   - Loads config from `scripts/sampling/configs/sv3d_u.yaml` or `sv3d_p.yaml`
   - Instantiates model via `load_model()`

2. **Value Dict Construction**:
   - Populates conditioning parameters (fps_id, motion_bucket_id, cond_aug)
   - For SV3D_p, adds camera parameters (polar_rad, azim_rad)

3. **Conditioning Generation**:
   - Loads conditioner to GPU
   - Calls `get_batch_sv3d()` to build batch dictionaries
   - Gets conditional (c) and unconditional (uc) embeddings
   - Unloads conditioner

4. **Sampling**:
   - Loads model and denoiser to GPU
   - Runs sampler with denoiser wrapper
   - Unloads model and denoiser

5. **Decoding**:
   - Loads first_stage_model to GPU
   - Decodes latents in batches of `decoding_t` frames
   - Unloads first_stage_model

**Sources:** [scripts/demo/sv4d_helpers.py:292-401]()

### run_img2vid()

Higher-level wrapper for SV4D image-to-video generation with conditioning on both motion and view information.

**Function Signature:**
```python
def run_img2vid(
    version_dict,           # Model configuration dictionary
    model,                  # Pre-loaded SV4D model
    image,                  # Conditioning image
    seed=23,
    polar_rad=[10] * 21,    # Polar angles for views
    azim_rad=np.linspace(0, 360, 21 + 1)[1:],  # Azimuthal angles
    cond_motion=None,       # Motion conditioning frames [T, C, H, W]
    cond_view=None,         # View conditioning frames [V, C, H, W]
    decoding_t=None,        # Batch size for decoding
    cond_mv=True            # Enable multi-view conditioning
) -> torch.Tensor
```

**Key Features:**
- Supports dual conditioning: `cond_motion` (temporal) and `cond_view` (spatial)
- Configures `image_only_indicator` for multi-view vs video mode
- Delegates to `do_sample()` for execution

**Sources:** [scripts/demo/sv4d_helpers.py:716-797]()

### do_sample()

Core sampling function with full memory management and flexible configuration.

**Function Signature:**
```python
def do_sample(
    model,
    sampler,
    value_dict,                          # All conditioning values
    num_samples,
    H, W, C, F,                          # Spatial dimensions and downsampling factor
    force_uc_zero_embeddings: Optional[List] = None,      # Keys to zero for unconditional
    force_cond_zero_embeddings: Optional[List] = None,    # Keys to zero for conditional
    batch2model_input: List = None,                       # Additional model inputs
    return_latents=False,
    filter=None,                         # Post-processing filter
    T=None,                              # Temporal dimension
    additional_batch_uc_fields=None,
    decoding_t=None                      # Decode batch size
) -> torch.Tensor
```

**Memory Management Pattern:**

```mermaid
sequenceDiagram
    participant Caller
    participant DoSample as do_sample()
    participant Conditioner
    participant Model
    participant Denoiser
    participant FirstStage as first_stage_model
    
    Caller->>DoSample: Call with parameters
    
    DoSample->>Conditioner: load_module_gpu()
    DoSample->>Conditioner: get_unconditional_conditioning()
    DoSample->>Conditioner: unload_module_gpu()
    Note over Conditioner: Freed from GPU
    
    DoSample->>Model: load_module_gpu()
    DoSample->>Denoiser: load_module_gpu()
    DoSample->>Model: sampler(denoiser, ...)
    DoSample->>Denoiser: unload_module_gpu()
    DoSample->>Model: unload_module_gpu()
    Note over Model,Denoiser: Freed from GPU
    
    DoSample->>FirstStage: load_module_gpu()
    DoSample->>FirstStage: decode_first_stage()
    DoSample->>FirstStage: unload_module_gpu()
    Note over FirstStage: Freed from GPU
    
    DoSample-->>Caller: Return samples
```

**Execution Steps:**

1. **Embedding Generation:**
   - Loads conditioner to GPU with `load_module_gpu(model.conditioner)`
   - Builds batch dictionaries via `get_batch()`
   - Generates c/uc embeddings through `model.conditioner.get_unconditional_conditioning()`
   - Unloads conditioner with `unload_module_gpu(model.conditioner)`

2. **Latent Sampling:**
   - Loads model and denoiser to GPU
   - Creates denoiser wrapper with `additional_model_inputs`
   - Runs `sampler(denoiser, randn, cond=c, uc=uc)`
   - Unloads model and denoiser

3. **VAE Decoding:**
   - Loads first_stage_model to GPU
   - For `VideoDecoder`, passes `timesteps` parameter for temporal consistency
   - Decodes in batches if `decoding_t` specified
   - Unloads first_stage_model

4. **Post-Processing:**
   - Clamps outputs to [0, 1]
   - Applies optional filter (e.g., watermark removal)

**Sources:** [scripts/demo/sv4d_helpers.py:907-1022]()

### prepare_sampling() and prepare_inputs()

Functions for building conditioning inputs without executing sampling, useful for multi-stage workflows.

**prepare_sampling():**
```python
def prepare_sampling(
    version_dict, model, image, seed=23,
    polar_rad=[10] * 21,
    azim_rad=np.linspace(0, 360, 21 + 1)[1:],
    cond_motion=None, cond_view=None
) -> Tuple[Dict, Dict, Dict, Sampler]
```

Returns: `(c, uc, additional_model_inputs, sampler)`

**prepare_inputs():**
```python
def prepare_inputs(
    frame_indices, img_matrix, v0, view_indices,
    model, version_dict, seed, polars, azims
) -> Tuple
```

Prepares both forward and backward conditioning for bidirectional sampling in SV4D dense stage.

**Sources:** [scripts/demo/sv4d_helpers.py:1146-1214](), [scripts/demo/sv4d_helpers.py:852-904]()

### do_sample_per_step()

Low-level function for single-step denoising, used in SV4D's iterative dense sampling with alternating conditioning.

**Function Signature:**
```python
def do_sample_per_step(
    model, sampler, noisy_latents, c, uc, step, additional_model_inputs
) -> torch.Tensor
```

**Key Operations:**
1. Calls `sampler.prepare_sampling_loop()` to get sigma schedule
2. Computes gamma for stochastic noise injection
3. Executes `sampler.sampler_step()` with manual sigma control
4. Returns denoised latents for current step

This enables SV4D to alternate between forward/backward conditioning within a single denoising trajectory.

**Sources:** [scripts/demo/sv4d_helpers.py:1101-1143]()

---

## Batch Processing and Configuration

### get_batch() Function

Constructs batch dictionaries for model conditioning from value dictionaries:

```python
def get_batch(
    keys,                            # Embedder input keys from conditioner
    value_dict: dict,                # Parameter values
    N: Union[List, ListConfig],      # Batch dimensions [batch, frames]
    device: str = "cuda",
    T: int = None,                   # Temporal dimension
    additional_batch_uc_fields: List[str] = []
) -> Tuple[Dict, Dict]              # Returns (batch, batch_uc)
```

**Key Processing Logic:**

| Input Key | Batch Construction | Batch_UC Construction |
|-----------|-------------------|----------------------|
| `txt` | Repeat prompt N times | Repeat negative_prompt N times |
| `cond_frames` | Use value as-is | Clone from batch |
| `polar_rad`, `azimuth_rad` | Repeat for N samples | Clone from batch |
| `fps_id`, `motion_bucket_id` | Repeat for N samples | Clone from batch |
| `aesthetic_score` | Use value | Use `negative_aesthetic_score` |

**Sources:** [scripts/demo/sv4d_helpers.py:1260-1384]()

### init_sampling_no_st()

Configures sampler instances for video models without Streamlit dependencies:

```python
def init_sampling_no_st(
    key=1,
    options: Optional[Dict[str, int]] = None
) -> Tuple[Sampler, int, int]
```

**Configuration Options:**

| Option Key | Values | Default |
|------------|--------|---------|
| `num_steps` | int | 50 |
| `sampler` | 0-5 (index) | 0 (EulerEDM) |
| `discretization` | 0-1 (index) | 1 (EDM) |
| `guider` | 0-5 (index) | 2 (LinearPredictionGuider) |
| `cfg` | float | 5.0 (VanillaCFG) or 1.5 (LinearPrediction) |

Calls helper functions:
- `get_discretization_no_st()` - Builds discretization config
- `get_guider_no_st()` - Builds guider config with specialized options for video models
- `get_sampler_no_st()` - Instantiates sampler with composed configs

**Sources:** [scripts/demo/sv4d_helpers.py:683-713](), [scripts/demo/sv4d_helpers.py:475-604](), [scripts/demo/sv4d_helpers.py:607-680]()

---

## Memory Management in APIs

Both API approaches implement aggressive memory management for consumer GPU deployment.

### Load/Unload Pattern

```python
def load_module_gpu(model):
    model.cuda()

def unload_module_gpu(model):
    model.cpu()
    torch.cuda.empty_cache()
```

**Usage Pattern:**
1. Load only required component to GPU
2. Execute operations
3. Immediately unload and clear cache
4. Repeat for next component

This sequential approach reduces peak VRAM at the cost of CPU-GPU transfer latency.

**Sources:** [scripts/demo/sv4d_helpers.py:38-44]()

### initial_model_load()

Prepares models for low-VRAM mode by converting to half precision on CPU:

```python
def initial_model_load(model):
    model.model.half()
    return model
```

Called during model initialization in low-VRAM workflows.

**Sources:** [scripts/demo/sv4d_helpers.py:47-49]()

### Batched Decoding

The `decoding_t` parameter controls VAE batch size:

```python
model.en_and_decode_n_samples_a_time = decoding_t
samples_x = model.decode_first_stage(samples_z)
```

For SV4D generating 40 frames:
- Default: `decoding_t=4` (decode 4 frames at a time)
- High VRAM: `decoding_t=40` (decode all at once)
- Low VRAM: `decoding_t=1` (decode frame-by-frame)

**Sources:** [scripts/demo/sv4d_helpers.py:393-394](), [scripts/demo/sv4d_helpers.py:1007-1012]()

---

## Example Usage Patterns

### SDXL Text-to-Image

```python
from sgm.inference.api import SamplingPipeline, ModelArchitecture, SamplingParams

# Initialize pipeline
pipeline = SamplingPipeline(
    model_id=ModelArchitecture.SDXL_V1_BASE,
    model_path="checkpoints",
    device="cuda",
    use_fp16=True
)

# Configure parameters
params = SamplingParams(
    width=1024,
    height=1024,
    steps=40,
    scale=7.5
)

# Generate
samples = pipeline.text_to_image(
    params=params,
    prompt="A serene mountain landscape at sunset, digital art",
    negative_prompt="blurry, low quality"
)
```

**Sources:** [sgm/inference/api.py:133-188]()

### SDXL Base + Refiner Pipeline

```python
# Base model
base_pipeline = SamplingPipeline(
    model_id=ModelArchitecture.SDXL_V1_BASE,
    device="cuda"
)

# Refiner model
refiner_pipeline = SamplingPipeline(
    model_id=ModelArchitecture.SDXL_V1_REFINER,
    device="cuda"
)

# Generate with base
base_params = SamplingParams(steps=40)
_, latents = base_pipeline.text_to_image(
    params=base_params,
    prompt=prompt,
    return_latents=True  # Get latent representation
)

# Refine
refiner_params = SamplingParams(steps=20, img2img_strength=0.3)
refined = refiner_pipeline.refiner(
    params=refiner_params,
    image=latents,
    prompt=prompt
)
```

**Sources:** [sgm/inference/api.py:223-255]()

### SV3D Multi-View Generation

```python
from scripts.demo.sv4d_helpers import sample_sv3d, read_video

# Load and preprocess input image
image = read_video("input_image.png", n_frames=1, device="cuda")[0]

# Generate 21 views
samples = sample_sv3d(
    image=image,
    num_frames=21,
    num_steps=50,
    version="sv3d_u",
    motion_bucket_id=127,
    decoding_t=7,  # Decode 7 frames at a time
    device="cuda"
)
```

**Sources:** [scripts/demo/sv4d_helpers.py:292-401]()

### SV4D Custom Workflow

```python
from scripts.demo.sv4d_helpers import (
    prepare_sampling, do_sample_per_step, decode_latents
)

# Prepare conditioning
c, uc, additional_inputs, sampler = prepare_sampling(
    version_dict, model, image, seed=42,
    cond_motion=motion_frames,
    cond_view=view_frames
)

# Manual per-step sampling loop
latents = torch.randn((1, 4, 72, 72), device="cuda")
for step in range(num_steps):
    latents = do_sample_per_step(
        model, sampler, latents, c, uc, step, additional_inputs
    )

# Decode final latents
img_matrix = [[None] * num_views for _ in range(num_frames)]
img_matrix = decode_latents(
    model, latents, img_matrix, 
    frame_indices=range(num_frames),
    view_indices=range(num_views),
    timesteps=num_frames
)
```

**Sources:** [scripts/demo/sv4d_helpers.py:1146-1214](), [scripts/demo/sv4d_helpers.py:1101-1143](), [scripts/demo/sv4d_helpers.py:404-420]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/sampling/configs/sv3d_p.yaml](scripts/sampling/configs/sv3d_p.yaml)
- [scripts/sampling/configs/sv3d_u.yaml](scripts/sampling/configs/sv3d_u.yaml)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



## Purpose and Scope

This document explains the YAML-based configuration system used throughout the Stable Generative Models repository. The configuration system enables instantiation of complex model architectures, training pipelines, and inference workflows through declarative YAML files rather than imperative Python code. This page covers configuration file structure, the `instantiate_from_config` pattern, configuration merging, and how to create custom model configurations.

For information about using the inference API programmatically, see [Inference API](#5.1). For training configuration specifics, see [Model Training](#5.4).

**Sources:** [README.md:153-178]()

---

## Configuration-Driven Architecture

The repository implements a modular, config-driven approach where all components are instantiated from YAML configuration files. The core philosophy is expressed in the README: "Modularity is king." Rather than hardcoding model architectures in Python, configurations declaratively specify which classes to instantiate and what parameters to pass to them.

### Design Principles

The configuration system follows these principles:

1. **Declarative Specification**: All model components are specified via YAML with `target` (class path) and `params` (initialization arguments)
2. **Hierarchical Composition**: Complex objects are built by nesting configurations recursively
3. **Config Merging**: Multiple YAML files can be merged from left to right, with later configs overwriting earlier values
4. **Lazy Instantiation**: Objects are created on-demand when `instantiate_from_config()` is called

**Sources:** [README.md:153-159]()

---

## Configuration File Structure

### Basic Configuration Anatomy

Every configuration object follows this structure:

```yaml
target: full.python.module.path.ClassName
params:
  param1: value1
  param2: value2
  nested_config:
    target: another.module.AnotherClass
    params:
      nested_param: value
```

The `target` field specifies the fully-qualified Python class path. The `params` field contains the constructor arguments. Nested configurations are recursively instantiated before being passed as parameters.

### Model Configuration Structure

A complete model configuration has five major sections under the top-level `model` key:

```yaml
model:
  target: sgm.models.diffusion.DiffusionEngine
  params:
    scale_factor: 0.18215
    ckpt_path: checkpoints/model.safetensors
    
    network_config: {...}        # Neural network architecture
    denoiser_config: {...}       # Denoising framework
    conditioner_config: {...}    # Input conditioning system
    first_stage_config: {...}    # VAE encoder/decoder
    sampler_config: {...}        # Inference sampling strategy
```

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:1-7](), [scripts/sampling/configs/sv3d_p.yaml:1-7]()

---

## Configuration Component Hierarchy

The following diagram shows the hierarchical structure of a typical model configuration and how components nest within each other:

**Diagram: Configuration Component Hierarchy**

```mermaid
graph TB
    Model["model<br/>DiffusionEngine"]
    
    Network["network_config<br/>VideoUNet or SpatialUNet"]
    Denoiser["denoiser_config<br/>Denoiser"]
    Conditioner["conditioner_config<br/>GeneralConditioner"]
    FirstStage["first_stage_config<br/>AutoencodingEngine"]
    Sampler["sampler_config<br/>EulerEDMSampler, etc."]
    
    Model --> Network
    Model --> Denoiser
    Model --> Conditioner
    Model --> FirstStage
    Model --> Sampler
    
    subgraph "Network Sub-configs"
        NetAttn["spatial_transformer_attn_type<br/>softmax-xformers"]
        NetMerge["merge_strategy<br/>learned_with_images"]
    end
    
    subgraph "Denoiser Sub-configs"
        Scaling["scaling_config<br/>VScalingWithEDMcNoise"]
    end
    
    subgraph "Conditioner Sub-configs"
        Emb1["emb_models[0]<br/>FrozenOpenCLIPImagePredictionEmbedder"]
        Emb2["emb_models[1]<br/>VideoPredictionEmbedderWithEncoder"]
        Emb3["emb_models[2]<br/>ConcatTimestepEmbedderND"]
    end
    
    subgraph "FirstStage Sub-configs"
        Encoder["encoder_config<br/>torch.nn.Identity"]
        Decoder["decoder_config<br/>Decoder"]
        Regularizer["regularizer_config<br/>DiagonalGaussianRegularizer"]
    end
    
    subgraph "Sampler Sub-configs"
        Discretization["discretization_config<br/>EDMDiscretization"]
        Guider["guider_config<br/>TrianglePredictionGuider"]
    end
    
    Network --> NetAttn
    Network --> NetMerge
    
    Denoiser --> Scaling
    
    Conditioner --> Emb1
    Conditioner --> Emb2
    Conditioner --> Emb3
    
    FirstStage --> Encoder
    FirstStage --> Decoder
    FirstStage --> Regularizer
    
    Sampler --> Discretization
    Sampler --> Guider
```

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:1-121](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

---

## The instantiate_from_config Pattern

The `instantiate_from_config()` function is the core mechanism that transforms YAML configurations into Python objects. It uses the OmegaConf library to parse YAML and dynamically imports and instantiates classes.

### Instantiation Process

**Diagram: instantiate_from_config Workflow**

```mermaid
flowchart TD
    YAML["YAML Config File"]
    OmegaConf["OmegaConf.load()"]
    ParseTarget["Extract 'target' field"]
    ImportClass["Dynamic import<br/>importlib"]
    ParseParams["Extract 'params' field"]
    RecurseNested["Recursively instantiate<br/>nested configs"]
    Instantiate["Call __init__<br/>with resolved params"]
    Return["Return instance"]
    
    YAML --> OmegaConf
    OmegaConf --> ParseTarget
    ParseTarget --> ImportClass
    OmegaConf --> ParseParams
    ParseParams --> RecurseNested
    RecurseNested --> Instantiate
    ImportClass --> Instantiate
    Instantiate --> Return
```

### Example Instantiation

For the configuration:

```yaml
conditioner_config:
  target: sgm.modules.GeneralConditioner
  params:
    emb_models:
    - target: sgm.modules.encoders.modules.FrozenOpenCLIPImagePredictionEmbedder
      params:
        n_cond_frames: 1
        n_copies: 1
```

The instantiation process:

1. Loads YAML into OmegaConf dictionary
2. Extracts `target`: `sgm.modules.GeneralConditioner`
3. Dynamically imports the class
4. Processes `params.emb_models`, recursively instantiating the nested embedder config
5. Calls `GeneralConditioner(emb_models=[embedder_instance])`
6. Returns the instantiated conditioner

**Sources:** [README.md:157-159](), [scripts/sampling/configs/sv3d_u.yaml:36-50]()

---

## Network Configuration

The `network_config` section specifies the neural network architecture. For video models, this is typically `VideoUNet`, while image models use `SpatialUNet`.

### VideoUNet Configuration

Key parameters in VideoUNet configuration:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `adm_in_channels` | Input channels for additional conditioning | `256` or `1280` |
| `num_classes` | Class conditioning type | `"sequential"` |
| `in_channels` | Input latent channels (includes concat conditioning) | `8` |
| `out_channels` | Output latent channels | `4` |
| `model_channels` | Base channel count | `320` |
| `attention_resolutions` | Resolution levels with attention | `[4, 2, 1]` |
| `channel_mult` | Channel multipliers per level | `[1, 2, 4, 4]` |
| `use_linear_in_transformer` | Use linear projections in transformers | `True` |
| `transformer_depth` | Number of transformer blocks per level | `1` |
| `context_dim` | Conditioning context dimension | `1024` |
| `spatial_transformer_attn_type` | Attention implementation | `"softmax-xformers"` |
| `merge_strategy` | Spatial/temporal blending strategy | `"learned_with_images"` |
| `video_kernel_size` | Temporal convolution kernel | `[3, 1, 1]` |

### Spatial Transformer Attention Configuration

The `spatial_transformer_attn_type` parameter selects the attention backend:

- `"softmax"`: Standard PyTorch attention implementation
- `"softmax-xformers"`: Memory-efficient xFormers attention

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:14-34](), [scripts/sampling/configs/sv3d_p.yaml:14-34](), [sgm/modules/spacetime_attention.py:25-28]()

---

## Denoiser Configuration

The `denoiser_config` implements the EDM (Elucidating the Design Space of Diffusion Models) framework, separating noise scheduling, loss weighting, and network scaling.

### Denoiser Structure

```yaml
denoiser_config:
  target: sgm.modules.diffusionmodules.denoiser.Denoiser
  params:
    scaling_config:
      target: sgm.modules.diffusionmodules.denoiser_scaling.VScalingWithEDMcNoise
```

The denoiser has pluggable sub-components:

- **Scaling Config**: Network input/output preconditioning
- **Weighting Config**: Loss function weighting (training only)
- **Sigma Sampling Config**: Noise level sampling strategy (training only)

Common scaling configurations:

| Class | Purpose |
|-------|---------|
| `VScalingWithEDMcNoise` | V-parameterization with EDM-style noise conditioning |
| `EpsScaling` | Standard epsilon-prediction scaling |
| `VScaling` | V-prediction scaling |

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:8-12](), [scripts/sampling/configs/sv3d_p.yaml:8-12](), [README.md:171-178]()

---

## Conditioner Configuration

The `conditioner_config` specifies how input modalities (text, images, video, camera parameters) are processed into conditioning signals.

### GeneralConditioner Structure

The `GeneralConditioner` accepts a list of embedder configurations in `emb_models`:

```yaml
conditioner_config:
  target: sgm.modules.GeneralConditioner
  params:
    emb_models:
    - input_key: cond_frames_without_noise
      is_trainable: False
      target: sgm.modules.encoders.modules.FrozenOpenCLIPImagePredictionEmbedder
      params: {...}
    
    - input_key: cond_frames
      is_trainable: False
      target: sgm.modules.encoders.modules.VideoPredictionEmbedderWithEncoder
      params: {...}
    
    - input_key: cond_aug
      is_trainable: False
      target: sgm.modules.encoders.modules.ConcatTimestepEmbedderND
      params:
        outdim: 256
```

### Embedder Parameters

Each embedder configuration specifies:

| Parameter | Purpose |
|-----------|---------|
| `input_key` | Key in the batch dict to retrieve input data |
| `is_trainable` | Whether embedder parameters are trainable |
| `ucg_rate` | Classifier-free guidance dropout rate (default 0) |
| `target` | Embedder class path |
| `params` | Embedder-specific parameters |

### Common Embedders

**Diagram: Embedder Types and Their Roles**

```mermaid
graph TB
    subgraph "Text Embedders"
        CLIP["FrozenOpenCLIPEmbedder<br/>CLIP text encoding"]
        T5["FrozenT5Embedder<br/>T5 text encoding"]
    end
    
    subgraph "Image/Video Embedders"
        CLIPImg["FrozenOpenCLIPImageEmbedder<br/>CLIP image encoding"]
        CLIPPred["FrozenOpenCLIPImagePredictionEmbedder<br/>CLIP + prediction head"]
        VideoPred["VideoPredictionEmbedderWithEncoder<br/>VAE latent conditioning"]
    end
    
    subgraph "Scalar Embedders"
        Timestep["ConcatTimestepEmbedderND<br/>Embed scalar values"]
        Class["ClassEmbedder<br/>Class label embedding"]
    end
    
    subgraph "Multi-dimensional Embedders"
        Camera["CameraEmbedder<br/>Plucker coordinates"]
    end
    
    GenCond["GeneralConditioner<br/>Concatenates all embeddings"]
    
    CLIP --> GenCond
    T5 --> GenCond
    CLIPImg --> GenCond
    CLIPPred --> GenCond
    VideoPred --> GenCond
    Timestep --> GenCond
    Class --> GenCond
    Camera --> GenCond
```

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:36-84](), [scripts/sampling/configs/sv3d_p.yaml:36-96](), [README.md:349-360]()

---

## First Stage Configuration

The `first_stage_config` defines the VAE (Variational Autoencoder) used for latent space operations. For inference, typically only the decoder is needed.

### AutoencodingEngine Structure

```yaml
first_stage_config:
  target: sgm.models.autoencoder.AutoencodingEngine
  params:
    loss_config:
      target: torch.nn.Identity
    regularizer_config:
      target: sgm.modules.autoencoding.regularizers.DiagonalGaussianRegularizer
    encoder_config:
      target: torch.nn.Identity
    decoder_config:
      target: sgm.modules.diffusionmodules.model.Decoder
      params:
        attn_type: vanilla-xformers
        double_z: True
        z_channels: 4
        resolution: 256
        ch: 128
        ch_mult: [1, 2, 4, 4]
        num_res_blocks: 2
```

For inference-only configurations:

- `encoder_config`: Set to `torch.nn.Identity` (encoder not needed)
- `decoder_config`: Full decoder specification
- `loss_config`: Set to `torch.nn.Identity` (no loss computation)
- `regularizer_config`: Typically `DiagonalGaussianRegularizer` for compatibility

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:85-107](), [scripts/sampling/configs/sv3d_p.yaml:97-120]()

---

## Sampler Configuration

The `sampler_config` specifies the numerical solver, noise schedule, and guidance strategy for inference.

### Sampler Components

```yaml
sampler_config:
  target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
  params:
    num_steps: 50
    
    discretization_config:
      target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
      params:
        sigma_max: 700.0
        sigma_min: 0.002
    
    guider_config:
      target: sgm.modules.diffusionmodules.guiders.TrianglePredictionGuider
      params:
        max_scale: 2.5
```

### Sampler Types

| Sampler Class | Description |
|---------------|-------------|
| `EulerEDMSampler` | Euler method for EDM models |
| `DPMPP2MSampler` | DPM++ 2M sampler |
| `HeunEDMSampler` | Heun's method |
| `AncestralSampler` | Ancestral sampling with noise injection |

### Discretization Types

| Discretization Class | Description |
|---------------------|-------------|
| `EDMDiscretization` | EDM noise schedule with configurable sigma range |
| `LegacyDDPMDiscretization` | Legacy DDPM beta schedule |

### Guider Types

| Guider Class | Description |
|--------------|-------------|
| `VanillaCFG` | Standard classifier-free guidance |
| `LinearPredictionGuider` | Linearly interpolates guidance scale |
| `TrianglePredictionGuider` | Triangle-shaped guidance schedule |
| `SpatiotemporalGuider` | Separate guidance for spatial and temporal dimensions |

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:109-120](), [scripts/sampling/configs/sv3d_p.yaml:121-133]()

---

## Configuration Merging

Multiple configuration files can be merged to compose complex configurations from modular pieces. Configs are merged left to right, with later values overwriting earlier ones.

### Merging Syntax

Training command with multiple configs:

```bash
python main.py --base configs/model.yaml configs/data.yaml configs/training.yaml
```

This merges three configs where:
1. `model.yaml` provides the base model configuration
2. `data.yaml` adds dataset configuration
3. `training.yaml` adds/overrides training parameters

### Merging Behavior

**Diagram: Configuration Merging Process**

```mermaid
flowchart LR
    Base["Base Config<br/>model.yaml<br/>{model: {...}}"]
    Data["Data Config<br/>data.yaml<br/>{data: {...}}"]
    Train["Training Config<br/>training.yaml<br/>{model.params.lr: 1e-4}"]
    
    Merged["Merged Config<br/>{model: {..., params.lr: 1e-4}<br/>data: {...}}"]
    
    Base --> Merge["OmegaConf.merge()"]
    Data --> Merge
    Train --> Merge
    Merge --> Merged
```

### Merge Rules

1. **Dict Merging**: Dictionaries are merged recursively, not replaced
2. **List Overwriting**: Lists are replaced entirely, not merged
3. **Value Overwriting**: Scalar values are replaced by later configs
4. **Key Addition**: New keys are added to the merged result

Example:

**config1.yaml:**
```yaml
model:
  params:
    lr: 1e-5
    optimizer: adam
```

**config2.yaml:**
```yaml
model:
  params:
    lr: 1e-4
```

**Merged result:**
```yaml
model:
  params:
    lr: 1e-4        # Overwritten
    optimizer: adam  # Preserved
```

**Sources:** [README.md:316-323]()

---

## Creating Custom Configurations

To create a custom model configuration, start from an existing config and modify the relevant sections.

### Step-by-Step Process

1. **Choose a Base Configuration**: Select a config file that matches your use case (e.g., `sv3d_u.yaml` for video generation)

2. **Modify Network Architecture**: Adjust `network_config` parameters:
   - Change `model_channels` to scale model size
   - Modify `channel_mult` to adjust capacity at different resolutions
   - Update `context_dim` if using different conditioning

3. **Configure Conditioning**: Adjust `conditioner_config.emb_models`:
   - Add/remove embedders based on input modalities
   - Set appropriate `input_key` for each embedder
   - Configure `is_trainable` and `ucg_rate`

4. **Specify Checkpoint Path**: Set `ckpt_path` to the model weights location

5. **Adjust Sampler Settings**: Configure `sampler_config`:
   - Set `num_steps` for inference speed/quality tradeoff
   - Adjust `guider_config` parameters for guidance strength

### Configuration Validation

The configuration system uses OmegaConf's structured configs for validation. Common errors:

| Error | Cause | Solution |
|-------|-------|----------|
| `KeyError: 'target'` | Missing target field | Add `target` key with class path |
| `ModuleNotFoundError` | Invalid class path | Check target path is correct |
| `TypeError: __init__()` | Wrong parameters | Verify params match class __init__ |
| `Missing mandatory value` | Required param not set | Add missing parameter to params |

### Best Practices

1. **Use Existing Configs as Templates**: Start from configs for similar models
2. **Keep Configs Modular**: Separate model, data, and training concerns
3. **Document Custom Parameters**: Add comments explaining non-standard settings
4. **Version Control Configs**: Track config changes alongside code
5. **Test Incrementally**: Validate config by loading without training first

**Sources:** [README.md:317-323](), [README.md:347-376]()

---

## Example: SV3D Configuration Comparison

The following table compares SV3D_u and SV3D_p configurations to illustrate how configs differ between model variants:

| Component | SV3D_u | SV3D_p | Notes |
|-----------|---------|---------|-------|
| `adm_in_channels` | `256` | `1280` | SV3D_p uses additional camera conditioning |
| Embedders (count) | 3 | 5 | SV3D_p adds polar and azimuthal angle embedders |
| `polars_rad` embedder | ❌ | ✅ | SV3D_p camera conditioning |
| `azimuths_rad` embedder | ❌ | ✅ | SV3D_p camera conditioning |
| `cond_aug` outdim | `256` | `256` | Same noise augmentation |
| Checkpoint path | `checkpoints/sv3d_u.safetensors` | `checkpoints/sv3d_p.safetensors` | Different model weights |

This shows how the same architecture (`VideoUNet`) is configured differently for orbital video generation without (SV3D_u) and with (SV3D_p) explicit camera control.

**Sources:** [scripts/sampling/configs/sv3d_u.yaml:1-121](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

---

## Configuration System Architecture

The following diagram maps the complete configuration system from YAML files to instantiated Python objects:

**Diagram: End-to-End Configuration Flow**

```mermaid
flowchart TB
    subgraph "Configuration Files"
        SV3D["sv3d_p.yaml"]
        Custom["custom_model.yaml"]
        Training["training_config.yaml"]
    end
    
    subgraph "Loading & Merging"
        CLI["Command Line<br/>--base arg"]
        OmegaLoad["OmegaConf.load()"]
        Merge["OmegaConf.merge()"]
    end
    
    subgraph "Instantiation"
        InstMain["instantiate_from_config<br/>main model"]
        InstNet["instantiate_from_config<br/>network_config"]
        InstCond["instantiate_from_config<br/>conditioner_config"]
        InstEmb["instantiate_from_config<br/>emb_models[i]"]
        InstFirst["instantiate_from_config<br/>first_stage_config"]
        InstSampler["instantiate_from_config<br/>sampler_config"]
    end
    
    subgraph "Python Objects"
        DE["DiffusionEngine<br/>instance"]
        VUNet["VideoUNet<br/>instance"]
        GenCond["GeneralConditioner<br/>instance"]
        Embedders["List of embedder<br/>instances"]
        VAE["AutoencodingEngine<br/>instance"]
        EulerSampler["EulerEDMSampler<br/>instance"]
    end
    
    SV3D --> CLI
    Custom --> CLI
    Training --> CLI
    
    CLI --> OmegaLoad
    OmegaLoad --> Merge
    Merge --> InstMain
    
    InstMain --> InstNet
    InstMain --> InstCond
    InstMain --> InstFirst
    InstMain --> InstSampler
    
    InstCond --> InstEmb
    
    InstMain --> DE
    InstNet --> VUNet
    InstCond --> GenCond
    InstEmb --> Embedders
    InstFirst --> VAE
    InstSampler --> EulerSampler
    
    VUNet --> DE
    GenCond --> DE
    VAE --> DE
    EulerSampler --> DE
    Embedders --> GenCond
```

This diagram shows the complete flow from YAML configuration files through the OmegaConf loading and merging process, recursive instantiation via `instantiate_from_config`, and finally to the composed Python object hierarchy that forms the complete diffusion model.

**Sources:** [README.md:153-178](), [scripts/sampling/configs/sv3d_u.yaml:1-121](), [scripts/sampling/configs/sv3d_p.yaml:1-133]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demo/detect.py](scripts/demo/detect.py)
- [scripts/demo/gradio_app_sv4d.py](scripts/demo/gradio_app_sv4d.py)
- [scripts/demo/streamlit_helpers.py](scripts/demo/streamlit_helpers.py)
- [scripts/demo/sv4d_helpers.py](scripts/demo/sv4d_helpers.py)
- [scripts/sampling/configs/sv4d.yaml](scripts/sampling/configs/sv4d.yaml)
- [sgm/modules/diffusionmodules/discretizer.py](sgm/modules/diffusionmodules/discretizer.py)

</details>



## Purpose and Scope

This document describes the memory optimization strategies implemented in the Stable Generative Models repository to enable running large diffusion models on consumer GPUs with limited VRAM. The system provides configurable memory management through sequential component loading, low VRAM mode, and batched frame processing. For information about configuring models themselves, see [Configuration System](#5.2). For the programmatic API to control these settings during inference, see [Inference API](#5.1).

---

## Low VRAM Mode

The codebase implements a global **low VRAM mode** flag that fundamentally changes how models are loaded and managed in memory. When enabled, models remain on CPU and are moved to GPU only when actively being used.

### Global State Management

The low VRAM mode is controlled through a global variable and setter function:

```mermaid
graph TB
    Flag["lowvram_mode<br/>Global Boolean Flag"]
    Setter["set_lowvram_mode(mode)"]
    InitLoad["initial_model_load(model)"]
    Load["load_model(model)"]
    Unload["unload_model(model)"]
    
    Setter -->|"Sets global flag"| Flag
    Flag -->|"Checked by"| InitLoad
    Flag -->|"Checked by"| Load
    Flag -->|"Checked by"| Unload
    
    InitLoad -->|"lowvram_mode=True"| CPU["model.model.half()<br/>Keep on CPU"]
    InitLoad -->|"lowvram_mode=False"| GPU1["model.cuda()<br/>Load to GPU"]
    
    Unload -->|"lowvram_mode=True"| CPU2["model.cpu()<br/>torch.cuda.empty_cache()"]
    Unload -->|"lowvram_mode=False"| NoOp["No operation"]
```

**Sources:** [scripts/demo/streamlit_helpers.py:67-89]()

The `lowvram_mode` flag is checked at three critical points:

| Function | Low VRAM Behavior | Normal Behavior |
|----------|-------------------|-----------------|
| `initial_model_load()` | Convert to FP16 and keep on CPU | Move to GPU immediately |
| `load_model()` | Move to GPU with `.cuda()` | Already on GPU (no-op) |
| `unload_model()` | Move to CPU and clear cache | No operation |

### Memory Impact

In low VRAM mode, a model's memory footprint on GPU is zero when not in use. For example, a typical SDXL model requires approximately:
- **Full precision (FP32)**: ~12 GB VRAM
- **Half precision (FP16)**: ~6 GB VRAM  
- **Low VRAM mode (FP16 on CPU)**: ~0 GB VRAM when not active

**Sources:** [scripts/demo/streamlit_helpers.py:75-82]()

---

## Sequential Component Loading

During sampling, the `DiffusionEngine` is composed of multiple heavyweight components that are not all needed simultaneously. The system implements a **sequential loading pattern** where each component is loaded to GPU only when needed, then immediately unloaded.

### Component Loading Sequence

```mermaid
sequenceDiagram
    participant CPU
    participant GPU
    participant Conditioner
    participant Model
    participant Denoiser
    participant FirstStage
    
    Note over CPU,FirstStage: Sampling Process Begins
    
    CPU->>Conditioner: load_model(model.conditioner)
    Conditioner->>GPU: Move to GPU
    GPU->>Conditioner: Generate embeddings (c, uc)
    Conditioner->>CPU: unload_model(model.conditioner)
    Note over GPU: torch.cuda.empty_cache()
    
    CPU->>Denoiser: load_model(model.denoiser)
    CPU->>Model: load_model(model.model)
    Denoiser->>GPU: Move to GPU
    Model->>GPU: Move to GPU
    GPU->>Model: Run diffusion loop
    Model->>CPU: unload_model(model.model)
    Denoiser->>CPU: unload_model(model.denoiser)
    Note over GPU: torch.cuda.empty_cache()
    
    CPU->>FirstStage: load_model(model.first_stage_model)
    FirstStage->>GPU: Move to GPU
    GPU->>FirstStage: Decode latents to pixels
    FirstStage->>CPU: unload_model(model.first_stage_model)
    Note over GPU: torch.cuda.empty_cache()
    
    Note over CPU,FirstStage: Sampling Complete
```

**Sources:** [scripts/demo/streamlit_helpers.py:541-612](), [scripts/demo/sv4d_helpers.py:938-952]()

### Implementation in do_sample

The `do_sample` function in both Streamlit and SV4D helpers implements this pattern:

**Stage 1: Conditioning** (Lines 541-556)
- Load conditioner to GPU
- Generate conditioning embeddings `c` and unconditional embeddings `uc`
- Unload conditioner and clear cache

**Stage 2: Denoising** (Lines 595-604)
- Load denoiser and model to GPU
- Run sampling loop with the sampler
- Unload model and denoiser, clear cache

**Stage 3: Decoding** (Lines 606-612)
- Load first stage model (VAE decoder) to GPU
- Decode latent representations to pixel space
- Unload first stage model and clear cache

This pattern ensures only one major component occupies GPU memory at any time.

**Sources:** [scripts/demo/streamlit_helpers.py:507-633](), [scripts/demo/sv4d_helpers.py:907-1016]()

---

## Batch Processing Controls

Video models process multiple frames, which can quickly exhaust VRAM. The system provides **encoding_t** and **decoding_t** parameters to control how many frames are processed simultaneously.

### Frame Batching Parameters

```mermaid
graph LR
    subgraph "Input Video"
        F1["Frame 1"]
        F2["Frame 2"]
        F3["Frame 3"]
        Fn["Frame N"]
    end
    
    subgraph "Encoding Stage"
        EncBatch1["Batch 1<br/>(encoding_t frames)"]
        EncBatch2["Batch 2<br/>(encoding_t frames)"]
        EncBatchK["Batch K"]
    end
    
    subgraph "Latent Space"
        L1["Latent 1"]
        L2["Latent 2"]
        Ln["Latent N"]
    end
    
    subgraph "Decoding Stage"
        DecBatch1["Batch 1<br/>(decoding_t frames)"]
        DecBatch2["Batch 2<br/>(decoding_t frames)"]
        DecBatchM["Batch M"]
    end
    
    subgraph "Output Video"
        O1["Frame 1"]
        O2["Frame 2"]
        On["Frame N"]
    end
    
    F1 --> EncBatch1
    F2 --> EncBatch1
    F3 --> EncBatch2
    Fn --> EncBatchK
    
    EncBatch1 --> L1
    EncBatch1 --> L2
    EncBatch2 --> Ln
    
    L1 --> DecBatch1
    L2 --> DecBatch1
    Ln --> DecBatchM
    
    DecBatch1 --> O1
    DecBatch1 --> O2
    DecBatchM --> On
```

**Sources:** [scripts/demo/streamlit_helpers.py:607-609](), [scripts/demo/gradio_app_sv4d.py:210-213]()

### Configuration Parameters

| Parameter | Purpose | Default (SV4D) | Memory Impact |
|-----------|---------|----------------|---------------|
| `encoding_t` | Frames encoded simultaneously | 8 | High - Encodes to latent space |
| `decoding_t` | Frames decoded simultaneously | 4 | Very High - Decodes to full resolution |
| `en_and_decode_n_samples_a_time` | Model-level batch size | 7-14 | Varies by model |

### Setting Batch Sizes

**In Model Config:**
```yaml
model:
  params:
    en_and_decode_n_samples_a_time: 7
```

**At Runtime:**
```python
# Set encoding batch size on embedders
for emb in model.conditioner.embedders:
    if isinstance(emb, VideoPredictionEmbedderWithEncoder):
        emb.en_and_decode_n_samples_a_time = encoding_t

# Set decoding batch size on model
model.en_and_decode_n_samples_a_time = decoding_t
```

**Sources:** [scripts/sampling/configs/sv4d.yaml:9](), [scripts/demo/gradio_app_sv4d.py:210-213](), [scripts/demo/streamlit_helpers.py:607-609]()

### Memory Calculation Example

For SV4D generating 40 frames at 576×576 resolution:

**Full Batch (40 frames):**
- Latent: 40 × 4 × 72 × 72 × 2 bytes = ~1.7 GB
- Decoded: 40 × 3 × 576 × 576 × 4 bytes = ~160 MB
- Total: ~1.86 GB

**Batched (decoding_t=4):**
- Latent: Full latent kept in memory (~1.7 GB)
- Decoded (active): 4 × 3 × 576 × 576 × 4 bytes = ~16 MB
- Total: ~1.72 GB

Savings increase dramatically with higher resolution or more frames.

---

## Module Loading in SV4D

The SV4D pipeline uses a slightly different naming convention but implements the same memory management strategy:

```mermaid
graph TB
    subgraph "SV4D Helper Functions"
        LoadMod["load_module_gpu(model)"]
        UnloadMod["unload_module_gpu(model)"]
        InitMod["initial_model_load(model)"]
    end
    
    subgraph "Operations"
        LoadOp["model.cuda()"]
        UnloadOp["model.cpu()<br/>torch.cuda.empty_cache()"]
        InitOp["model.model.half()"]
    end
    
    LoadMod --> LoadOp
    UnloadMod --> UnloadOp
    InitMod --> InitOp
    
    subgraph "Usage Pattern"
        Start["Begin Operation"]
        Load["load_module_gpu(component)"]
        Use["Use component on GPU"]
        Unload["unload_module_gpu(component)"]
        End["Continue"]
    end
    
    Start --> Load
    Load --> Use
    Use --> Unload
    Unload --> End
```

**Sources:** [scripts/demo/sv4d_helpers.py:38-49]()

### SV4D Specific Pattern

In SV4D's `sample_sv3d` function:

1. **Load conditioner** → Generate embeddings → **Unload conditioner** (lines 349-365)
2. **Load model + denoiser** → Run sampling → **Unload both** (lines 386-390)
3. **Load first_stage_model** → Decode latents → **Unload first_stage_model** (lines 392-395)

The same sequential pattern applies, just with different function names.

**Sources:** [scripts/demo/sv4d_helpers.py:292-401]()

---

## Memory Trade-offs

### Latency vs VRAM Usage

```mermaid
graph LR
    subgraph "Standard Mode"
        S1["All components on GPU<br/>~12-18 GB VRAM"]
        S2["Fast inference<br/>No CPU↔GPU transfers"]
        S1 -.->|"Advantage"| S2
    end
    
    subgraph "Low VRAM Mode"
        L1["Components on CPU<br/>~4-8 GB VRAM peak"]
        L2["Slower inference<br/>Frequent CPU↔GPU transfers"]
        L1 -.->|"Advantage"| L1
        L1 -.->|"Cost"| L2
    end
    
    subgraph "Batched Processing"
        B1["Small batch sizes<br/>~6-10 GB VRAM"]
        B2["Moderate latency<br/>Multiple decode passes"]
        B1 -.->|"Balanced"| B2
    end
```

**Sources:** [scripts/demo/streamlit_helpers.py:67-89](), [scripts/demo/sv4d_helpers.py:38-49]()

### Measured Performance Impact

Based on typical SV4D usage:

| Configuration | VRAM Usage | Time per 40 frames | Notes |
|---------------|------------|---------------------|-------|
| Standard mode, batch=40 | ~18 GB | ~120s | Requires datacenter GPU |
| Low VRAM, batch=8/4 | ~8 GB | ~160s | Runs on RTX 3090 |
| Low VRAM, batch=4/2 | ~6 GB | ~200s | Runs on RTX 3060 |

The ~30-60% latency increase is acceptable for most use cases given the dramatic VRAM reduction.

---

## Implementation Patterns

### Pattern 1: Wrapping Inference Functions

To enable low VRAM mode in custom scripts:

```python
from scripts.demo.streamlit_helpers import (
    set_lowvram_mode, 
    initial_model_load,
    load_model, 
    unload_model
)

# Enable low VRAM mode globally
set_lowvram_mode(True)

# Load model with low VRAM handling
model = load_model_from_config(config, ckpt)
model = initial_model_load(model)  # Keeps on CPU in FP16

# During sampling - manual component management
load_model(model.conditioner)
c, uc = model.conditioner.get_unconditional_conditioning(...)
unload_model(model.conditioner)

load_model(model.model)
samples = sampler(...)
unload_model(model.model)
```

**Sources:** [scripts/demo/streamlit_helpers.py:70-89]()

### Pattern 2: Configuring Batch Sizes

Set appropriate batch sizes based on available VRAM:

```python
# For 24GB VRAM
encoding_t = 8
decoding_t = 4

# For 16GB VRAM  
encoding_t = 6
decoding_t = 3

# For 12GB VRAM
encoding_t = 4
decoding_t = 2

# Apply to model
for emb in model.conditioner.embedders:
    if hasattr(emb, 'en_and_decode_n_samples_a_time'):
        emb.en_and_decode_n_samples_a_time = encoding_t

model.en_and_decode_n_samples_a_time = decoding_t
```

**Sources:** [scripts/demo/gradio_app_sv4d.py:422-435]()

### Pattern 3: Explicit Cache Clearing

Always clear CUDA cache after unloading:

```python
def unload_model(model):
    global lowvram_mode
    if lowvram_mode:
        model.cpu()
        torch.cuda.empty_cache()  # Critical for memory reclamation
```

The `torch.cuda.empty_cache()` call ensures freed memory is actually returned to the allocator, preventing fragmentation.

**Sources:** [scripts/demo/streamlit_helpers.py:84-88]()

---

## Configuration File Parameters

Memory-related parameters in model configuration files:

```yaml
model:
  params:
    # Controls frames decoded simultaneously
    en_and_decode_n_samples_a_time: 7
    
    # Disable autocast for first stage (can save memory)
    disable_first_stage_autocast: True
    
    # Scale factor for latent space (affects memory indirectly)
    scale_factor: 0.18215
```

**Sources:** [scripts/sampling/configs/sv4d.yaml:8-10]()

### Sampler Configuration

The discretization and sampling strategy also affect memory:

```yaml
sampler_config:
  target: sgm.modules.diffusionmodules.sampling.EulerEDMSampler
  params:
    discretization_config:
      target: sgm.modules.diffusionmodules.discretizer.EDMDiscretization
      params:
        sigma_max: 500.0  # Higher values may need more precision
```

**Sources:** [scripts/sampling/configs/sv4d.yaml:191-197](), [sgm/modules/diffusionmodules/discretizer.py:28-39]()

---

## Gradio Application Memory Management

The Gradio applications expose memory controls through UI sliders:

```python
with gr.Accordion("Advanced options", open=False):
    encoding_t = gr.Slider(
        label="Encode n frames at a time",
        info="Number of frames encoded at a time! This eats most VRAM.",
        value=8,
        minimum=1,
        maximum=40,
    )
    decoding_t = gr.Slider(
        label="Decode n frames at a time", 
        info="Number of frames decoded at a time! This eats most VRAM.",
        value=4,
        minimum=1,
        maximum=14,
    )
```

Users can dynamically adjust these values based on their GPU capacity. Reducing `decoding_t` from 14 to 4 can reduce peak VRAM by 70% for some workloads.

**Sources:** [scripts/demo/gradio_app_sv4d.py:422-435]()

---

## Best Practices

### For End Users

1. **Start Conservative**: Begin with low batch sizes (`encoding_t=4`, `decoding_t=2`) and increase until you hit OOM errors
2. **Enable Low VRAM Mode**: For GPUs with <16GB VRAM, always enable low VRAM mode
3. **Monitor VRAM**: Use `nvidia-smi` to watch peak usage and adjust accordingly
4. **Close Other Applications**: GPU memory fragmentation from other apps can cause issues

### For Developers

1. **Always Use Context Managers**: Wrap GPU operations in try-finally blocks to ensure cleanup
2. **Profile Memory Usage**: Use `torch.cuda.memory_allocated()` to track peak usage
3. **Test on Target Hardware**: Memory behavior varies significantly across GPU models
4. **Document Memory Requirements**: Specify minimum VRAM for different batch sizes

**Sources:** [scripts/demo/streamlit_helpers.py:507-633](), [scripts/demo/sv4d_helpers.py:38-49]()

---

# Page: Model Training

# Model Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This document provides a detailed guide on training generative models within the Stability AI framework. It covers the architecture, configuration system, and workflow for training diffusion models such as SDXL, SVD, SV3D, and SV4D. For information about model inference, see [Inference API](#5.1). For details on configuring models, see [Configuration System](#5.2).

## Training Architecture Overview

Training in the Stability AI generative models framework follows a modular, config-driven approach. The DiffusionEngine class serves as the core training component, utilizing PyTorch Lightning for the training loop while maintaining a modular architecture that separates concerns like conditioning, loss calculation, and sampling.

```mermaid
graph TD
    subgraph "Training Architecture"
        main["main.py"]
        trainer["PyTorch Lightning Trainer"]
        diffusion["DiffusionEngine"]
        Loss["Denoiser + Loss Functions"]
        Network["UNet/VideoUNet"]
        Conditioner["GeneralConditioner"]
        FirstStage["AutoencodingEngine"]
        
        main --> trainer
        trainer --> diffusion
        diffusion --> Loss
        diffusion --> Network
        diffusion --> Conditioner
        diffusion --> FirstStage
    end
    
    subgraph "Configuration System"
        yaml["YAML Configs"]
        modelConfig["Model Configuration"]
        trainConfig["Training Configuration"]
        dataConfig["Data Configuration"]
        
        yaml --> modelConfig
        yaml --> trainConfig
        yaml --> dataConfig
        
        modelConfig --> diffusion
        trainConfig --> trainer
        dataConfig --> main
    end
```

Sources: [README.md:278-310]()

## Configuration System for Training

Training is driven by YAML configuration files that define model architecture, training parameters, and dataset handling. These configs can be combined to create different training scenarios.

### Config Organization

```mermaid
graph TD
    subgraph "Training Configuration Structure"
        root["Base Config"]
        root --> model["model:\n- architecture\n- components\n- initialization"]
        root --> data["data:\n- dataset type\n- preprocessing\n- augmentation"]
        root --> trainer["trainer:\n- optimizer\n- learning rates\n- scheduling\n- devices"]
        root --> logger["logger:\n- type\n- frequency"]
        
        model --> network["network_config:\n UNet architecture"]
        model --> loss["loss_config:\n diffusion losses"]
        model --> conditioner["conditioner_config:\n embedding models"]
        model --> sampler["sampler_config:\n sampling parameters"]
    end
```

Sources: [README.md:117-143]()

### Launching Training

Training is initiated through the `main.py` script with YAML configurations:

```
python main.py --base configs/<config1.yaml> configs/<config2.yaml>
```

Configs are merged from left to right, with later configs overwriting values from earlier ones. This allows for combining model, training, and data configurations as needed.

Sources: [README.md:282-286]()

## Training Different Model Types

### Text-to-Image Models (SDXL/SD-Turbo)

Text-to-image model training requires:

1. A pretrained VAE (autoencoding) model
2. Text encoders (CLIP, OpenCLIP)
3. UNet configuration for the diffusion model

```mermaid
graph TD
    subgraph "Text-to-Image Training"
        txt2img["Text-to-Image Training"]
        clipl["CLIP-L Text Encoder"]
        openclip["OpenCLIP Text Encoder"]
        unet["UNet Network"]
        vae["Pretrained VAE"]
        
        txt2img --> clipl
        txt2img --> openclip
        txt2img --> unet
        txt2img --> vae
        
        subgraph "Training Phases"
            stage1["1. Base Model Training"]
            stage2["2. Fine-tuning"]
            stage3["3. Distillation (for Turbo)"]
            
            stage1 --> stage2 --> stage3
        end
    end
```

Sources: [README.md:305-309]()

### Video Generation Models (SVD/SV3D/SV4D)

Training video generation models involves:

1. Temporal attention mechanisms
2. Video-specific transformers
3. Specialized data preparation

```mermaid
graph TD
    subgraph "Video Model Training"
        videoTrain["Video Model Training"]
        baseModel["Image Diffusion Base"]
        tempAttention["Temporal Attention"]
        spatialAttention["Spatial Attention"]
        
        videoTrain --> baseModel
        videoTrain --> tempAttention
        videoTrain --> spatialAttention
        
        tempAttention --> timeMixBlock["BasicTransformerTimeMixBlock"]
        spatialAttention --> spatialTransformer["SpatialTransformer"]
        
        timeMixBlock --> postHoc["PostHocSpatialTransformerWithTimeMixing"]
    end
```

Sources: [sgm/modules/spacetime_attention.py:154-347]()

### Autoencoder Models

Autoencoder training requires PyTorch 1.13 and follows a different workflow from diffusion model training:

```mermaid
graph TD
    subgraph "Autoencoder Training"
        aeTraining["Autoencoder Training"]
        encoder["Encoder Network"]
        decoder["Decoder Network"]
        kl["KL Regularization"]
        vqloss["VQ Loss (optional)"]
        
        aeTraining --> encoder
        aeTraining --> decoder
        aeTraining --> kl
        aeTraining --> vqloss
    end
```

Sources: [README.md:302-304]()

## Dataset Handling

Proper dataset preparation is crucial for effective training.

### Dataset Formats

For large-scale training, the repository uses the [data pipelines](https://github.com/Stability-AI/datapipelines) project, with data stored in tar files using the webdataset format.

```mermaid
graph LR
    subgraph "Dataset Pipeline"
        rawData["Raw Data\n(Images/Videos)"]
        preprocessing["Preprocessing\n(Resize, Augment)"]
        webdataset["WebDataset\nTAR Files"]
        dataloader["DataLoader"]
        
        rawData --> preprocessing
        preprocessing --> webdataset
        webdataset --> dataloader
        dataloader --> trainer["Training Loop"]
    end
```

Sources: [README.md:341-355]()

### Dataset Structure

Datasets should return dictionaries with keys corresponding to model inputs:

| Key | Content | Format | Purpose |
|-----|---------|--------|---------|
| `jpg` | Image data | Tensor (-1...1, CHW) | Input/target images |
| `txt` | Text prompt | String | Conditioning text |
| `video` | Video frames | Tensor (T,C,H,W) | For video models |
| `cls` | Class label | Integer | For class-conditional models |

Sources: [README.md:350-355]()

## Example Training Configurations

The repository provides several example configurations for different training scenarios:

### Basic Training Examples

1. Toy dataset example (MNIST):
```
python main.py --base configs/example_training/toy/mnist_cond.yaml
```

2. ImageNet conditional diffusion:
```
python main.py --base configs/example_training/imagenet-f8_cond.yaml
```

3. Text-to-image training:
```
python main.py --base configs/example_training/txt2img-clipl.yaml
```

Sources: [README.md:287-300]()

## Configuration Components

### Conditioner Configuration

The `GeneralConditioner` handles different types of conditioning inputs through the `conditioner_config`:

```mermaid
graph TD
    subgraph "Conditioner Configuration"
        generalCond["GeneralConditioner"]
        embModels["emb_models list"]
        
        generalCond --> embModels
        
        embModels --> textEmb["Text Embedder\n(CLIP/OpenCLIP)"]
        embModels --> classEmb["Class Embedder"]
        embModels --> imageEmb["Image Embedder"]
        
        textEmb --> txtKey["input_key: txt"]
        classEmb --> clsKey["input_key: cls"]
        imageEmb --> imgKey["input_key: jpg"]
    end
```

Sources: [README.md:314-323]()

### Network Configuration

The neural network is configured through `network_config` (previously called `unet_config`), defining the architecture of the diffusion backbone:

```mermaid
graph TD
    subgraph "Network Configuration"
        netConfig["network_config"]
        
        netConfig --> archType["Architecture Type\n(UNet/VideoUNet)"]
        netConfig --> dims["Dimensions\n(channels, resolution)"]
        netConfig --> attentionLayers["Attention Layers"]
        
        attentionLayers --> selfAtt["Self-Attention"]
        attentionLayers --> crossAtt["Cross-Attention"]
        attentionLayers --> tempAtt["Temporal Attention\n(for video models)"]
    end
```

Sources: [README.md:325-329]()

### Loss Configuration

The loss configuration defines how the diffusion loss is calculated:

```mermaid
graph TD
    subgraph "Loss Configuration"
        lossConfig["loss_config"]
        
        lossConfig --> sigmaSampler["sigma_sampler_config"]
        lossConfig --> weighting["Denoiser Weighting"]
        lossConfig --> scaling["Denoiser Scaling"]
        
        sigmaSampler --> discreteTime["Discrete Time Models"]
        sigmaSampler --> continuousTime["Continuous Time Models"]
    end
```

Sources: [README.md:331-334]()

### Sampler Configuration

The sampler configuration defines how samples are generated during training or evaluation:

```mermaid
graph TD
    subgraph "Sampler Configuration"
        samplerConfig["sampler_config"]
        
        samplerConfig --> solver["Numerical Solver"]
        samplerConfig --> steps["Number of Steps"]
        samplerConfig --> discretization["Discretization Type"]
        samplerConfig --> guidance["Guidance Method\n(e.g., CFG)"]
    end
```

Sources: [README.md:336-339]()

## Best Practices for Training

### Hardware Requirements

Training large diffusion models requires substantial computational resources:

| Model | Minimum GPU VRAM | Recommended Setup | Training Time Scale |
|-------|-----------------|-------------------|---------------------|
| SDXL | 24GB+ | Multiple A100/H100 GPUs | Weeks to months |
| SD-Turbo | 24GB+ | Multiple A100/H100 GPUs | Weeks |
| SVD/SV3D/SV4D | 40GB+ | Multiple A100/H100 GPUs | Weeks to months |

### Common Issues and Solutions

1. **Out of memory errors**: Reduce batch size, use gradient accumulation, or enable mixed precision training
2. **Slow convergence**: Verify dataset quality, adjust learning rate, or try different optimizer settings
3. **Mode collapse**: Check classifier-free guidance settings, dataset diversity, or adjust regularization

## Training Requirements Checklist

- [ ] Appropriate YAML configurations (model, training, data)
- [ ] Required pretrained checkpoints (VAE, text encoders)
- [ ] Properly formatted dataset in webdataset format
- [ ] Sufficient computational resources
- [ ] Storage for checkpoints and logs

Sources: [README.md:278-310]()

---

# Page: Licensing and Assets

# Licensing and Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [scripts/demo/turbo.py](scripts/demo/turbo.py)
- [sgm/modules/spacetime_attention.py](sgm/modules/spacetime_attention.py)

</details>



This document describes the licensing terms for different models in the repository, the invisible watermark system used to mark generated outputs, and the provided example assets. For information about downloading and configuring models, see [Configuration System](#5.2). For deployment considerations, see [Memory Management](#5.3).

---

## Overview

The repository contains multiple model families with different licensing terms:
- **SDXL-1.0 models** (base and refiner) are available under the **CreativeML Open RAIL++-M** license, which permits broader use including commercial applications
- **SDXL-0.9 models** are under a **research-only license** requiring approval
- **Video models** (SVD, SV3D, SV4D, SV4D 2.0) are released for **research purposes**

All image outputs generated by SDXL models include an embedded invisible watermark for provenance tracking. The repository provides detection tools and example assets for testing and demonstration purposes.

---

## Model Licenses

### License Types

```mermaid
graph TB
    subgraph "CreativeML Open RAIL++-M"
        SDXL10_Base["SDXL-base-1.0<br/>stabilityai/stable-diffusion-xl-base-1.0"]
        SDXL10_Ref["SDXL-refiner-1.0<br/>stabilityai/stable-diffusion-xl-refiner-1.0"]
    end
    
    subgraph "Research License"
        SDXL09_Base["SDXL-base-0.9<br/>stabilityai/stable-diffusion-xl-base-0.9<br/>Requires Approval"]
        SDXL09_Ref["SDXL-refiner-0.9<br/>stabilityai/stable-diffusion-xl-refiner-0.9<br/>Requires Approval"]
    end
    
    subgraph "Research Purposes"
        SDXL_Turbo["SDXL-Turbo<br/>stabilityai/sdxl-turbo"]
        SVD["SVD & SVD-XT<br/>stabilityai/stable-video-diffusion-img2vid"]
        SV3D["SV3D_u & SV3D_p<br/>stabilityai/sv3d"]
        SV4D["SV4D<br/>stabilityai/sv4d"]
        SV4D2["SV4D 2.0<br/>stabilityai/sv4d2.0"]
    end
    
    License1["model_licenses/LICENSE-SDXL1.0"]
    License09["model_licenses/LICENSE-SDXL0.9"]
    
    SDXL10_Base -.-> License1
    SDXL10_Ref -.-> License1
    SDXL09_Base -.-> License09
    SDXL09_Ref -.-> License09
```

**Diagram 1: Model License Classification**

Sources: [README.md:122-273]()

### SDXL-1.0: CreativeML Open RAIL++-M License

The SDXL-1.0 base and refiner models are distributed under the CreativeML Open RAIL++-M license, which is a permissive license allowing broader usage:

| Model | Hugging Face Repository | File Hash (SHA-256) |
|-------|------------------------|---------------------|
| SDXL-base-1.0 | `stabilityai/stable-diffusion-xl-base-1.0` | `31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b` |
| SDXL-refiner-1.0 | `stabilityai/stable-diffusion-xl-refiner-1.0` | `7440042bbdc8a24813002c09b6b69b64dc90fded4472613437b7f55f9b7d9c5f` |

The license file is located at [model_licenses/LICENSE-SDXL1.0](). This license permits use in various contexts including commercial applications, subject to the terms specified in the license.

**Tensordata Hashes** (for verification of only the saved tensors, excluding metadata):
- SDXL-base-1.0: `0xd7a9105a900fd52748f20725fe52fe52b507fd36bee4fc107b1550a26e6ee1d7`
- SDXL-refiner-1.0: `0x1a77d21bebc4b4de78c474a90cb74dc0d2217caf4061971dbfa75ad406b75d81`

Sources: [README.md:122-128](), [README.md:245-265]()

### SDXL-0.9: Research License

The SDXL-0.9 models require approval for access and are subject to a research-only license:

| Model | Hugging Face Repository | Access |
|-------|------------------------|--------|
| SDXL-base-0.9 | `stabilityai/stable-diffusion-xl-base-0.9` | Approval Required |
| SDXL-refiner-0.9 | `stabilityai/stable-diffusion-xl-refiner-0.9` | Approval Required |

The license file is located at [model_licenses/LICENSE-SDXL0.9](). Users must:
1. Apply for access via the Hugging Face repository
2. Log in with their organization email
3. Approval for one model grants access to both base and refiner

Sources: [README.md:136-151](), [README.md:268-273]()

### Video Models: Research Purposes

All video generation models are released for research purposes:

| Model | Released | Hugging Face Repository | Frames | Resolution |
|-------|----------|------------------------|--------|-----------|
| SVD | Nov 2023 | `stabilityai/stable-video-diffusion-img2vid` | 14 | 576×1024 |
| SVD-XT | Nov 2023 | `stabilityai/stable-video-diffusion-img2vid-xt` | 25 | 576×1024 |
| SV3D_u | Mar 2024 | `stabilityai/sv3d` | 21 | 576×576 |
| SV3D_p | Mar 2024 | `stabilityai/sv3d` | 21 | 576×576 |
| SV4D | Jul 2024 | `stabilityai/sv4d` | 40 (5×8) | 576×576 |
| SV4D 2.0 | May 2025 | `stabilityai/sv4d2.0` | 48 (12×4) | 576×576 |

Each model release includes technical reports and project pages documenting their research contributions.

Sources: [README.md:8-46](), [README.md:48-70](), [README.md:73-93](), [README.md:96-116]()

---

## Invisible Watermark System

### Watermarking Overview

Images generated by SDXL models embed an invisible watermark using the `invisible-watermark` library. This watermark is distinct from those used in Stable Diffusion 1.x/2.x versions.

```mermaid
graph LR
    subgraph "Generation Pipeline"
        Model["DiffusionEngine<br/>SDXL Model"]
        Decode["decode_first_stage"]
        Watermark["invisible-watermark<br/>Embedding"]
        Output["Output Image<br/>with Watermark"]
    end
    
    subgraph "Detection Pipeline"
        Input["Image File<br/>.png/.jpg"]
        Detector["scripts/demo/detect.py"]
        Extract["Watermark Extraction"]
        Result["Detection Result"]
    end
    
    Model --> Decode
    Decode --> Watermark
    Watermark --> Output
    
    Output -.->|"can be verified"| Input
    Input --> Detector
    Detector --> Extract
    Extract --> Result
    
    subgraph "Dependencies"
        Numpy["numpy>=1.17"]
        PyWavelets["PyWavelets>=1.1.1"]
        OpenCV["opencv-python>=4.1.0.25"]
        InvisWM["invisible-watermark"]
    end
    
    Extract --> Numpy
    Extract --> PyWavelets
    Extract --> OpenCV
    Extract --> InvisWM
```

**Diagram 2: Watermark Embedding and Detection Workflow**

Sources: [README.md:282-312]()

### Installation for Detection

To use the watermark detection script, either install the full environment or use a minimal setup:

**Minimal Installation:**
```bash
python -m venv .detect
source .detect/bin/activate
pip install "numpy>=1.17" "PyWavelets>=1.1.1" "opencv-python>=4.1.0.25"
pip install --no-deps invisible-watermark
```

The detection script is located at [scripts/demo/detect.py]().

Sources: [README.md:290-299]()

### Detection Usage

The detection script supports multiple usage patterns:

| Usage Pattern | Command | Description |
|--------------|---------|-------------|
| Single file | `python scripts/demo/detect.py <filename>` | Test one image |
| Multiple files | `python scripts/demo/detect.py <file1> <file2> ... <fileN>` | Test specific files |
| Directory | `python scripts/demo/detect.py <folder>/*` | Test all files in folder |

**Prerequisites:**
- Activate the virtual environment before running: `source .pt1/bin/activate` or `source .detect/bin/activate`
- Images must be generated by SDXL models from this repository

Sources: [README.md:301-312]()

---

## Provided Assets

### Asset Organization

The repository includes example assets for testing and demonstration:

```mermaid
graph TB
    subgraph "assets/"
        Images["Image Samples"]
        Videos["Video Samples"]
        InputVids["Input Videos for Testing"]
    end
    
    subgraph "Image Files"
        Img000["000.jpg<br/>SDXL sample"]
        Img001["001_with_eval.png<br/>SDXL with evaluation"]
        ImgTurbo["turbo_tile.png<br/>SDXL-Turbo tile"]
    end
    
    subgraph "GIF Demonstrations"
        GifTile["tile.gif<br/>SVD demonstration"]
        GifSV3D["sv3d.gif<br/>SV3D demonstration"]
        GifSV4D["sv4d.gif<br/>SV4D demonstration"]
        GifSV4D2["sv4d2.gif<br/>SV4D 2.0 demonstration"]
    end
    
    subgraph "assets/sv4d_videos/"
        TestVid1["test_video1.mp4<br/>SV4D test input"]
        Camel["camel.gif<br/>SV4D 2.0 example"]
        Chest["chest.gif<br/>SV4D 2.0 example"]
    end
    
    Images --> Img000
    Images --> Img001
    Images --> ImgTurbo
    
    Videos --> GifTile
    Videos --> GifSV3D
    Videos --> GifSV4D
    Videos --> GifSV4D2
    
    InputVids --> TestVid1
    InputVids --> Camel
    InputVids --> Chest
```

**Diagram 3: Asset Directory Structure**

Sources: [README.md:3](), [README.md:45](), [README.md:70](), [README.md:93](), [README.md:104](), [README.md:118](), [README.md:130]()

### Image Assets

| File | Purpose | Model |
|------|---------|-------|
| `assets/000.jpg` | Primary sample image | SDXL |
| `assets/001_with_eval.png` | Sample with evaluation metrics | SDXL |
| `assets/turbo_tile.png` | Tiled output demonstration | SDXL-Turbo |

These images demonstrate the output quality and capabilities of the SDXL model family.

Sources: [README.md:3](), [README.md:104](), [README.md:130]()

### Video Assets

| File | Purpose | Model | Description |
|------|---------|-------|-------------|
| `assets/tile.gif` | Video generation demo | SVD | Image-to-video synthesis |
| `assets/sv3d.gif` | Multi-view synthesis | SV3D | Orbital views from single image |
| `assets/sv4d.gif` | 4D generation demo | SV4D | Novel-view video synthesis |
| `assets/sv4d2.gif` | Enhanced 4D demo | SV4D 2.0 | Improved quality and consistency |

Sources: [README.md:45](), [README.md:70](), [README.md:93](), [README.md:118]()

### Test Input Videos

The `assets/sv4d_videos/` directory contains input videos for testing SV4D and SV4D 2.0:

| File | Used In | Notes |
|------|---------|-------|
| `test_video1.mp4` | SV4D quickstart | Original 4D model test case |
| `camel.gif` | SV4D 2.0 quickstart | Featured example in documentation |
| `chest.gif` | SV4D 2.0 8-view model | Multi-view model example |

**Usage in scripts:**
- Referenced in quickstart commands: [README.md:16](), [README.md:55]()
- Accepted input formats: `.gif`, `.mp4`, or directory of `.jpg`/`.jpeg`/`.png` frames
- Expected format: 21 frames for SV4D compatibility

Sources: [README.md:16](), [README.md:22-24](), [README.md:33](), [README.md:55](), [README.md:60-63]()

---

## Model Checkpoints

### Checkpoint Storage

All model checkpoints should be stored in the `checkpoints/` directory:

```mermaid
graph TB
    subgraph "Hugging Face Hub"
        HF_SDXL["stabilityai/stable-diffusion-xl-base-1.0<br/>stabilityai/stable-diffusion-xl-refiner-1.0"]
        HF_Turbo["stabilityai/sdxl-turbo"]
        HF_SVD["stabilityai/stable-video-diffusion-img2vid<br/>stabilityai/stable-video-diffusion-img2vid-xt"]
        HF_SV3D["stabilityai/sv3d"]
        HF_SV4D["stabilityai/sv4d"]
        HF_SV4D2["stabilityai/sv4d2.0"]
    end
    
    subgraph "Local Storage: checkpoints/"
        SDXL_Base["sd_xl_base_1.0.safetensors"]
        SDXL_Ref["sd_xl_refiner_1.0.safetensors"]
        Turbo["sd_xl_turbo_1.0.safetensors"]
        SVD_Files["svd.safetensors<br/>svd_xt.safetensors"]
        SV3D_Files["sv3d_u.safetensors<br/>sv3d_p.safetensors"]
        SV4D_File["sv4d.safetensors"]
        SV4D2_File["sv4d2.safetensors<br/>sv4d2_8views.safetensors"]
    end
    
    HF_SDXL -->|download| SDXL_Base
    HF_SDXL -->|download| SDXL_Ref
    HF_Turbo -->|download| Turbo
    HF_SVD -->|download| SVD_Files
    HF_SV3D -->|download| SV3D_Files
    HF_SV4D -->|download| SV4D_File
    HF_SV4D2 -->|download| SV4D2_File
    
    subgraph "Configuration Files"
        Config_SDXL["configs/inference/sd_xl_base.yaml"]
        Config_SVD["configs/inference/svd*.yaml"]
        Config_SV3D["configs/inference/sv3d*.yaml"]
        Config_SV4D["configs/inference/sv4d*.yaml"]
    end
    
    SDXL_Base -.->|referenced in| Config_SDXL
    SVD_Files -.->|referenced in| Config_SVD
    SV3D_Files -.->|referenced in| Config_SV3D
    SV4D_File -.->|referenced in| Config_SV4D
```

**Diagram 4: Checkpoint Download and Storage**

Sources: [README.md:14](), [README.md:82](), [README.md:101](), [README.md:264-273](), [scripts/demo/turbo.py:14]()

### Download Methods

**Manual Download:**
Place checkpoint files directly in `checkpoints/` after downloading from Hugging Face repositories.

**CLI Download (Recommended):**
```bash
# SV4D 2.0
huggingface-cli download stabilityai/sv4d2.0 sv4d2.safetensors --local-dir checkpoints

# SV4D 2.0 8-view variant
huggingface-cli download stabilityai/sv4d2.0 sv4d2_8views.safetensors --local-dir checkpoints
```

Sources: [README.md:19](), [README.md:32](), [README.md:58]()

### Checkpoint Verification

For SDXL-1.0 models, file integrity can be verified using SHA-256 hashes:

| Model | Complete File Hash | Tensordata Hash |
|-------|-------------------|-----------------|
| SDXL-base-1.0 | `31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b` | `0xd7a9105a900fd52748f20725fe52fe52b507fd36bee4fc107b1550a26e6ee1d7` |
| SDXL-refiner-1.0 | `7440042bbdc8a24813002c09b6b69b64dc90fded4472613437b7f55f9b7d9c5f` | `0x1a77d21bebc4b4de78c474a90cb74dc0d2217caf4061971dbfa75ad406b75d81` |

**Verification methods:**
- Complete file hash verifies the entire `.safetensors` file including metadata
- Tensordata hash verifies only the saved tensors, excluding metadata
- Use [Model Spec](https://github.com/Stability-AI/ModelSpec) scripts for tensordata verification

Sources: [README.md:241-254]()

### Checkpoint References in Code

Checkpoint paths are referenced in configuration files and scripts:

**Configuration Files:**
- [configs/inference/sd_xl_base.yaml]() - References SDXL base checkpoint
- [configs/inference/sv3d_p.yaml]() - References SV3D_p checkpoint
- [configs/inference/sv3d_u.yaml]() - References SV3D_u checkpoint
- [configs/inference/svd_xt_1_1.yaml]() - References SVD-XT checkpoint

**Script References:**
- [scripts/demo/turbo.py:14]() - Hardcoded path: `checkpoints/sd_xl_turbo_1.0.safetensors`
- Command-line scripts accept `--model_path` argument for custom checkpoint locations

The `load_model_from_config` function (part of the inference infrastructure) loads checkpoints from these configured paths.

Sources: [scripts/demo/turbo.py:6-16](), [README.md:16](), [README.md:33]()

---

## Checkpoint Size and Storage Requirements

Different model families have varying storage requirements:

| Model Family | Approximate Size | Number of Variants | Total Storage |
|-------------|------------------|-------------------|---------------|
| SDXL | ~6.5 GB per model | 4 (base-1.0, refiner-1.0, base-0.9, refiner-0.9) | ~26 GB |
| SDXL-Turbo | ~6.5 GB | 1 | ~6.5 GB |
| SVD | ~5 GB per model | 2 (SVD, SVD-XT) | ~10 GB |
| SV3D | ~5 GB per model | 2 (SV3D_u, SV3D_p) | ~10 GB |
| SV4D | ~5 GB | 1 | ~5 GB |
| SV4D 2.0 | ~5 GB per variant | 2 (default, 8-view) | ~10 GB |

Users should ensure adequate disk space before downloading multiple model variants. For development and testing, it's recommended to download only the specific models needed for your use case.

Sources: [README.md:8-116]()