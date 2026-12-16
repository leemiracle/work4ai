<!-- source: DeepWiki mcp.deepwiki.com · repo Stability-AI/generative-models · page 2 Core Architecture · fetched 2026-11-19 -->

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

