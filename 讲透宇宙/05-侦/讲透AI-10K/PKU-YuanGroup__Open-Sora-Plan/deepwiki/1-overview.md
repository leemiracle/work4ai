<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Prompt_Refiner.md](docs/Prompt_Refiner.md)
- [opensora/models/prompt_refiner/inference.py](opensora/models/prompt_refiner/inference.py)
- [opensora/models/prompt_refiner/merge.py](opensora/models/prompt_refiner/merge.py)
- [opensora/models/prompt_refiner/train.py](opensora/models/prompt_refiner/train.py)

</details>



Open-Sora-Plan is an open-source project aimed at recreating capabilities similar to OpenAI's Sora model for high-quality video generation. This page provides a comprehensive introduction to the project's architecture, components, and capabilities. For specific implementation details, refer to the specialized sections within this documentation.

The project supports:
- Text-to-video generation: Create videos from textual descriptions
- Image-to-video generation: Transform static images into dynamic videos
- Video enhancement: Improve generated video quality through techniques like frame interpolation and super resolution

For training procedures, see [Training System](#5), and for usage information, see [Inference System](#6).

## Project Goals

Open-Sora-Plan strives to build an accessible, community-driven implementation that can generate high-quality videos from text or image inputs. Key objectives include:

1. Creating a scalable architecture for video generation
2. Supporting multiple input modalities (text, images)
3. Producing videos with high visual quality and temporal consistency
4. Maintaining open-source availability for research and applications
5. Providing compatibility with diverse hardware platforms

Sources: [README.md:3-7]()

## System Architecture

The Open-Sora-Plan system consists of several interconnected components that work together to enable video generation from text or images.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interaction"
        Web["Gradio Web Interface"]
        CLI["Command Line Interface"]
    end

    subgraph "Core Components"
        VE["VAE Models (WFVAE/CausalVideoVAE)"]
        DM["Diffusion Models (OpenSoraDiffusionModel)"]
        PR["Prompt Refiner (OpenSoraCaptionRefiner)"]
        VE --> |"compression/decompression"| LR["Latent Representation"]
        DM --> LR
        PR --> |"improves"| TP["Text Prompts"]
        TP --> DM
    end
    
    subgraph "Data Pipeline"
        DP["Data Preprocessing"]
        DL["Data Loading (T2V_dataset)"]
        TR["Transformations (MaskProcessor)"]
        DP --> DL
        DL --> TR
    end
    
    subgraph "Training Systems"
        TT2V["Text-to-Video Training"]
        TI2V["Image-to-Video Training"]
        TVE["VAE Training"]
    end
    
    subgraph "Post-Processing"
        SR["Super Resolution"]
        FI["Frame Interpolation"]
    end

    Web --> TP
    CLI --> TP
    
    DL --> TT2V
    DL --> TI2V
    DL --> TVE
    
    TT2V --> DM
    TI2V --> DM
    TVE --> VE
    
    LR --> VE
    VE --> |"decoding"| Out["Generated Video"]
    Out --> SR
    Out --> FI
```

The system follows a modular architecture where:
1. **User Interaction Layer**: Provides interfaces for users to input prompts and configure generation parameters
2. **Core Components**: Handle the fundamental operations of video generation
3. **Data Pipeline**: Manages data preparation for training and inference
4. **Training Systems**: Specialized modules for training different model types
5. **Post-Processing**: Enhances the quality of generated videos

Sources: [README.md:5-7](), [README.md:59-72]()

## Key Components

### Variational Autoencoders (VAE)

The project employs two main types of VAE models:

1. **CausalVideoVAE**: An earlier architecture that provides good compression with causal convolution, allowing simultaneous inference of images and videos.
2. **WFVAE (Wavelet Frequency VAE)**: A more advanced model introduced in v1.3.0 that leverages wavelet transforms for better latent representation.

VAEs serve as the compression/decompression backbone of the system, encoding videos into latent space (compression by 256 times) and decoding latent representations back into videos.

Sources: [README.md:59-61]()

### Diffusion Models

The diffusion models are responsible for generating video content in latent space. The architecture has evolved from:
- 2+1D architecture (v1.0.0 and v1.1.0)
- 3D full attention (v1.2.0)
- Skiparse attention (v1.3.0)

These models process text embeddings and/or image encodings to progressively denoise random latent representations into coherent video content.

Sources: [README.md:62-64]()

### Prompt Refiner

```mermaid
flowchart LR
    subgraph "Prompt Refinement Process"
        TP["Basic Text Prompt"] --> PR["OpenSoraCaptionRefiner"]
        PR --> EP["Enhanced Prompt"]
        EP --> TE["Text Encoder"]
        TE --> EM["Text Embeddings"]
        EM --> DM["Diffusion Model"]
    end
```

The prompt refiner enhances basic text inputs by adding details about:
- Subject descriptions
- Actions
- Scene descriptions
- Camera language
- Lighting and atmosphere

This component significantly improves the quality and control of video generation by providing more detailed guidance to the diffusion model.

Sources: [opensora/models/prompt_refiner/inference.py:6-25](), [opensora/models/prompt_refiner/merge.py:35-37](), [docs/Prompt_Refiner.md:1-16]()

## Model Evolution

Open-Sora-Plan has evolved through several versions, each introducing significant architectural improvements.

```mermaid
flowchart TD
    subgraph "v1.0.0"
        V10_VAE["CausalVideoVAE"]
        V10_DM["2+1D Diffusion Architecture"]
    end
    
    subgraph "v1.1.0"
        V11_VAE["Enhanced CausalVideoVAE"]
        V11_DM["Improved 2+1D Diffusion"]
    end
    
    subgraph "v1.2.0"
        V12_VAE["Unified CausalVideoVAE"]
        V12_DM["3D Full Attention"]
        V12_SP["Sequence Parallelism"]
        V12_DR["Dynamic Resolution/Duration"]
    end
    
    subgraph "v1.3.0"
        V13_VAE["WFVAE (Wavelet Frequency)"]
        V13_DM["Skiparse Attention"]
        V13_PR["Prompt Refiner"]
        V13_CC["Causal Cache"]
    end
    
    V10_VAE --> V11_VAE
    V11_VAE --> V12_VAE
    V12_VAE --> V13_VAE
    
    V10_DM --> V11_DM
    V11_DM --> V12_DM
    V12_DM --> V13_DM
    
    V12_SP --> V13_DM
    V12_DR --> V13_DM
```

Key evolutionary milestones:
- **v1.0.0**: Initial implementation with 2+1D architecture
- **v1.1.0**: Enhanced video quality and length
- **v1.2.0**: Introduction of 3D full attention architecture
- **v1.3.0**: Integration of WFVAE, prompt refiner, sparse attention, and other optimizations

Sources: [README.md:34-47]()

## Data Flow

The following diagram illustrates the data flow during both training and inference:

```mermaid
flowchart LR
    subgraph "Training Flow"
        TD["Training Data"] --> DP["Data Preprocessing"]
        DP --> VAE_E["VAE Encoder"]
        VAE_E --> LR["Latent Representation"]
        TP["Text Prompt"] --> TE["Text Encoder"]
        TE --> TE_E["Text Embeddings"]
        LR --> DT["Diffusion Training Loop"]
        TE_E --> DT
        DT --> DM["Diffusion Model"]
    end
    
    subgraph "Inference Flow"
        TP2["Text Prompt"] --> PR["Prompt Refiner"]
        PR --> TE2["Text Encoder"]
        TE2 --> TE_E2["Text Embeddings"]
        TE_E2 --> DM2["Diffusion Model"]
        DM2 --> LR2["Latent Representation"]
        LR2 --> VAE_D["VAE Decoder"]
        VAE_D --> GV["Generated Video"]
        
        II["Input Image"] --> IP["Image Preprocessing"]
        IP --> VAE_E2["VAE Encoder"]
        VAE_E2 --> LR3["Image Latent"]
        LR3 --> DM2
    end
    
    DM --> DM2
```

During training:
1. Video data is processed and encoded into latent representations
2. Text prompts are encoded into embeddings
3. The diffusion model is trained to generate latent representations from noise, conditioned on text embeddings

During inference:
1. Text prompts (optionally refined) are processed
2. For image-to-video, input images are encoded into latent representations
3. The diffusion model progressively denoises to generate latent representations
4. The VAE decoder converts latents into video frames

Sources: [README.md:150-166]()

## Hardware Support and Optimization

Open-Sora-Plan supports both GPU and Huawei NPU hardware platforms for training and inference. Various optimization techniques are implemented to improve memory efficiency:

| Optimization Technique | Description | Usage |
|------------------------|-------------|-------|
| Offload EMA | Moves EMA model to CPU | `--offload_ema` flag |
| VAE Tiling | Processes chunks of inputs | `--enable_tiling` flag |
| CPU Offloading | Offloads components when not in use | `--extra_save_mem` flag |
| Memory-Efficient Inference | Combined offloading techniques | `--save_memory` flag |
| Mixed Precision | Uses lower precision where appropriate | `--vae_fp32` to disable |
| Sequence Parallelism | Distributes computation across devices | Automatically applied in v1.2.0+ |

These optimizations enable running large models with limited VRAM resources (e.g., generating 93×480p videos within 24GB VRAM).

Sources: [README.md:168-180]()

## Further Reading

For more detailed information on specific aspects of the system, please refer to:
- [Architecture](#2) - Detailed system architecture
- [Core Components](#3) - In-depth explanation of key components
- [Data Pipeline](#4) - Data preparation and processing
- [Training System](#5) - Model training procedures
- [Inference System](#6) - Video generation workflows

---

