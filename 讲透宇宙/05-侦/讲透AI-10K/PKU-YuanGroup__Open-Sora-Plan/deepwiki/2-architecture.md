<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-YuanGroup/Open-Sora-Plan · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/Prompt_Refiner.md](docs/Prompt_Refiner.md)
- [docs/Report-v1.0.0.md](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md](docs/Report-v1.1.0.md)
- [opensora/models/prompt_refiner/inference.py](opensora/models/prompt_refiner/inference.py)
- [opensora/models/prompt_refiner/merge.py](opensora/models/prompt_refiner/merge.py)
- [opensora/models/prompt_refiner/train.py](opensora/models/prompt_refiner/train.py)
- [scripts/accelerate_configs/hostfile](scripts/accelerate_configs/hostfile)
- [scripts/accelerate_configs/multi_node_example.yaml](scripts/accelerate_configs/multi_node_example.yaml)

</details>



This document provides a high-level overview of the Open-Sora-Plan system architecture and its components. It describes the foundational structure of the system, how different components interact, and how the architecture has evolved across different versions. For specific information about individual components, please refer to [Core Components](#3) or for model evolution details, see [Model Evolution](#2.1).

## System Overview

Open-Sora-Plan is an open-source implementation aimed at reproducing OpenAI's Sora model for high-quality text-to-video and image-to-video generation. The system follows a modular architecture that consists of several key components:

1. **Core Components**: Variational autoencoders (VAEs), diffusion models, and prompt refiners
2. **Data Pipeline**: Data preprocessing, loading, and transformation systems
3. **Training Systems**: Specialized training processes for different generation tasks
4. **Inference Systems**: Generation workflows for different input types
5. **Deployment Options**: Web interfaces and Docker containers

```mermaid
graph TD
    subgraph "User Interaction Layer"
        UI[Gradio Web Interface]
        CLI[Command Line Interface]
    end

    subgraph "Core Components"
        DM[Diffusion Models]
        VAE[Video VAE Models]
        PR[Prompt Refiner]
    end

    subgraph "Data Processing"
        DP[Data Preprocessing]
        DL[Data Loading]
    end

    subgraph "Training Systems"
        T2V[Text-to-Video Training]
        I2V[Image-to-Video Training]
        VAET[VAE Training]
    end

    subgraph "Inference Systems"
        T2VG[Text-to-Video Generation]
        I2VG[Image-to-Video Generation]
        VE[Video Enhancement]
    end

    UI --> T2VG
    UI --> I2VG
    CLI --> T2VG
    CLI --> I2VG
    
    DP --> DL
    DL --> T2V
    DL --> I2V
    DL --> VAET
    
    T2V --> DM
    I2V --> DM
    VAET --> VAE
    
    PR --> T2VG
    PR --> I2VG
    
    DM --> T2VG
    DM --> I2VG
    VAE --> T2VG
    VAE --> I2VG
    VAE --> VE
    
    T2VG --> VE
    I2VG --> VE
```

Sources: 
- [README.md:5-9]()
- [README.md:39-46]()

## Component Interactions

The system interacts through a series of well-defined workflows for both training and inference:

```mermaid
flowchart LR
    subgraph "Training Flow"
        TD[Training Data] --> DP[Data Preprocessing]
        DP --> VE[VAE Encoder]
        VE --> LR[Latent Representation]
        TP[Text Prompt] --> TE[Text Encoder]
        TE --> TE_E[Text Embeddings]
        LR --> DT[Diffusion Training]
        TE_E --> DT
        DT --> DM[Diffusion Model]
    end
    
    subgraph "Inference Flow"
        TP2[Text Prompt] --> PR[Prompt Refiner]
        PR --> TE2[Text Encoder]
        TE2 --> TE_E2[Text Embeddings]
        TE_E2 --> DM2[Diffusion Model]
        DM2 --> LR2[Latent Representation]
        LR2 --> VD[VAE Decoder]
        VD --> GV[Generated Video]
        
        II[Input Image] --> IP[Image Preprocessing]
        IP --> VE2[VAE Encoder]
        VE2 --> LR3[Latent Representation]
        LR3 --> DM2
    end
    
    DM --> DM2
```

Sources:
- [README.md:149-166]()
- [docs/Report-v1.0.0.md:48-63]()
- [docs/Report-v1.1.0.md:65-75]()

The above diagram illustrates two key workflows:

1. **Training Flow**: Raw video data is preprocessed and encoded into latent representations using the VAE encoder. Text prompts are encoded into embeddings. The diffusion model is trained to generate latent representations that match the encoded videos, conditioned on text embeddings.

2. **Inference Flow**: Text prompts (optionally refined by the prompt refiner) are encoded and fed to the trained diffusion model, which generates latent representations. These are then decoded by the VAE decoder to produce videos. For image-to-video generation, input images are encoded and used as additional conditioning.

## Hardware Architecture

Open-Sora-Plan is designed to run on different hardware configurations with optimizations for distributed training:

```mermaid
graph TD
    subgraph "Hardware Support"
        GPU["GPU Support"]
        NPU["Huawei NPU Support"]
    end
    
    subgraph "Distributed Training Strategies"
        DDP["Distributed Data Parallel"]
        SP["Sequence Parallelism"]
        ZeRO["ZeRO Optimizer"]
    end
    
    subgraph "Memory Optimizations"
        TL["Tiling Mechanisms"]
        GC["Gradient Checkpointing"]
        AMP["Automatic Mixed Precision"]
        EO["EMA Model Offloading"]
    end
    
    GPU --> DDP
    NPU --> DDP
    GPU --> SP
    NPU --> SP
    
    DDP --> ZeRO
    
    ZeRO --> EO
    TL --> VAE_OPT["VAE Optimization"]
    GC --> DDP
    AMP --> DDP
```

Sources:
- [README.md:111-128]()
- [README.md:168-178]()
- [scripts/accelerate_configs/multi_node_example.yaml:1-18]()
- [scripts/accelerate_configs/hostfile:1-16]()

The system supports both GPU and Huawei NPU hardware, with various optimization strategies:

1. **Distributed Training**: Implemented through Distributed Data Parallel (DDP) and sequence parallelism for processing longer videos
2. **Memory Optimizations**: Including gradient checkpointing, mixed precision training, and tiling mechanisms
3. **Resource Management**: Features like EMA model offloading and VAE tiling to reduce memory usage

## Video Autoencoder Architecture

The video autoencoder is a key component that compresses video data into latent representations for efficient processing:

```mermaid
classDiagram
    class WFVAEModel {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    class CausalVideoVAE {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    class TemporalModule {
        +TemporalAvgPool
        +CausalConv3D
        +forward(x)
    }
    
    WFVAEModel -- TemporalModule: "uses in v1.3.0"
    CausalVideoVAE -- TemporalModule: "uses in v1.0.0-v1.2.0"
```

Sources:
- [docs/Report-v1.0.0.md:50-71]()
- [docs/Report-v1.1.0.md:66-93]()

The VAE architecture has evolved from CausalVideoVAE to WFVAE (Wavelet Frequency VAE):

1. **CausalVideoVAE**: Uses causal 3D convolutions for temporal modeling, allowing joint training of images and videos
2. **Temporal Module**: Combines temporal average pooling with causal convolutions to balance detail preservation and temporal coherence
3. **WFVAE**: Introduced in v1.3.0, enhances quality through wavelet-based processing of frequency components

## Diffusion Model Architecture

The diffusion model is responsible for generating high-quality video latents from text or image conditions:

```mermaid
classDiagram
    class OpenSoraDiffusionModel {
        +forward(latent_model_input, prompt_embeds, ...)
        +enable_model_cpu_offload()
        +enable_sequential_cpu_offload()
    }
    
    class OpenSoraCaptionRefiner {
        +get_refiner_output(prompt)
    }
    
    class AttentionProcessor {
        +__call__(attn, hidden_states, encoder_hidden_states, ...)
    }
    
    class UNet {
        +forward(sample, timestep, encoder_hidden_states, ...)
    }
    
    OpenSoraDiffusionModel -- UNet: contains
    OpenSoraDiffusionModel -- AttentionProcessor: uses
    OpenSoraDiffusionModel .. OpenSoraCaptionRefiner: enhances prompt for
```

Sources:
- [opensora/models/prompt_refiner/inference.py:6-25]()
- [opensora/models/prompt_refiner/train.py:32-44]()
- [docs/Report-v1.0.0.md:83-91]()

The diffusion model architecture has evolved across versions:
1. **v1.0.0-v1.1.0**: 2+1D architecture separating spatial and temporal processing
2. **v1.2.0**: 3D full attention for joint spatiotemporal modeling
3. **v1.3.0**: Skiparse attention for more efficient processing of long videos

## Prompt Refiner

The prompt refiner enhances text prompts for better video generation:

```mermaid
flowchart LR
    UP["User Prompt"] --> PR["Prompt Refiner"]
    PR --> TP["Enhanced Prompt"]
    TP --> TE["Text Encoder"]
    TE --> DM["Diffusion Model"]
    
    subgraph "Prompt Refiner Implementation"
        LLM["LLaMA 3.1 Model"] --> Template["Refinement Template"]
        Template --> Output["Refined Output"]
    end
```

Sources:
- [opensora/models/prompt_refiner/inference.py:6-25]()
- [opensora/models/prompt_refiner/train.py:7-11]()
- [docs/Prompt_Refiner.md:1-56]()

The prompt refiner:
1. Takes user input text and enhances it with subject descriptions, actions, scene details, and camera language
2. Uses a fine-tuned LLaMA 3.1 model trained on a dataset of 32,555 prompt pairs
3. Improves video generation quality by providing more descriptive and dynamic prompts

## Training and Inference Pipelines

The system implements separate pipelines for training and inference:

| Component | Training Pipeline | Inference Pipeline |
|-----------|-------------------|-------------------|
| Data Processing | Batch processing with length-grouped sampling | Single input processing |
| VAE Usage | Only encoder for latent conversion | Encoder for input conversion, decoder for output generation |
| Memory Optimization | Gradient checkpointing, mixed precision | Tiling, model offloading |
| Prompt Processing | Direct text embedding | Optional prompt refinement |
| Hardware Support | Multi-node distributed training | Single node with memory optimizations |

Sources:
- [README.md:149-166]()
- [README.md:168-178]()
- [docs/Report-v1.0.0.md:83-91]()

The training pipeline prioritizes efficient batch processing and distributed training, while the inference pipeline focuses on quality and memory efficiency to handle generation on limited hardware.

## Version-Specific Architectures

Open-Sora-Plan has evolved significantly across versions, with each introducing architectural improvements:

```mermaid
flowchart TD
    subgraph "v1.0.0"
        V10_VAE["CausalVideoVAE"]
        V10_DM["2+1D Diffusion Model"]
        V10_P["Basic Text Prompts"]
    end
    
    subgraph "v1.1.0"
        V11_VAE["Enhanced Temporal Module"]
        V11_DM["Improved 2+1D Model"]
        V11_P["Longer Video Support"]
    end
    
    subgraph "v1.2.0"
        V12_VAE["Unified Downsampling"]
        V12_DM["3D Full Attention"]
        V12_SP["Sequence Parallelism"]
        V12_DR["Dynamic Resolution"]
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
    
    V10_P --> V11_P
    V11_P --> V12_SP
    V12_SP --> V13_PR
```

Sources:
- [README.md:34-47]()
- [docs/Report-v1.0.0.md:1-16]()
- [docs/Report-v1.1.0.md:1-19]()

Key improvements across versions include:
1. **v1.0.0**: Initial implementation with CausalVideoVAE and 2+1D diffusion model
2. **v1.1.0**: Enhanced temporal module and support for longer videos
3. **v1.2.0**: Transition to 3D full attention and dynamic resolution/duration handling
4. **v1.3.0**: Introduction of WFVAE, skiparse attention, and prompt refiner

## Deployment Options

Open-Sora-Plan offers multiple deployment options:

1. **Gradio Web Interface**: For interactive video generation through a web UI
2. **Command Line Interface**: For programmatic video generation
3. **Docker Environment**: For containerized deployment

The system is designed to work on both GPU and Huawei NPU hardware, with various optimizations for resource-constrained environments.

Sources:
- [README.md:71-80]()
- [README.md:111-128]()

## Memory Optimization Techniques

To handle the substantial memory requirements of video generation, Open-Sora-Plan implements several optimization techniques:

1. **VAE Tiling**: Processes videos in tiles to maintain constant memory usage regardless of video length or resolution
2. **EMA Model Offloading**: Offloads the EMA model to CPU when not in use during training
3. **Sequential CPU Offloading**: Moves model components to CPU when not needed during inference
4. **Mixed Precision Training**: Uses lower precision (FP16/BF16) for certain operations
5. **Extra Memory Saving Mode**: Temporarily offloads text encoder and VAE to CPU when not in use

These optimizations enable training and inference on hardware with limited VRAM (as low as 24GB).

Sources:
- [README.md:168-178]()
- [docs/Report-v1.1.0.md:112-122]()

## Conclusion

The Open-Sora-Plan architecture provides a comprehensive framework for text-to-video and image-to-video generation. Its modular design allows for continuous improvement and adaptation to different hardware configurations. The system has evolved significantly across versions, with each iteration bringing improvements in video quality, generation capabilities, and resource efficiency.

For more detailed information about specific components, please refer to the dedicated wiki pages for [Core Components](#3), [Data Pipeline](#4), and [Training System](#5).

---

