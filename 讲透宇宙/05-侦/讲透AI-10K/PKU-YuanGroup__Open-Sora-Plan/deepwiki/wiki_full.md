# Page: Overview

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

# Page: Architecture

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

# Page: Model Evolution

# Model Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/Report-v1.0.0.md](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md](docs/Report-v1.1.0.md)
- [docs/Report-v1.2.0.md](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [scripts/accelerate_configs/hostfile](scripts/accelerate_configs/hostfile)
- [scripts/accelerate_configs/multi_node_example.yaml](scripts/accelerate_configs/multi_node_example.yaml)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)

</details>



This document traces the architectural evolution of the Open-Sora-Plan system across its major releases (v1.0.0 through v1.3.0). It provides technical details on how the model architecture has progressed to achieve better performance, efficiency, and capabilities in text-to-video and image-to-video generation. For information on training processes, see [Training System](#5).

## Overview of Version Progression

The Open-Sora-Plan has undergone significant architectural changes across its versions, each addressing specific limitations of the previous iteration while introducing new capabilities.

```mermaid
timeline
    title "Open-Sora-Plan Version Evolution"
    section v1.0.0 (March 2024)
        CausalVideoVAE : "4×8×8 compression ratio"
        2+1D Diffusion Model : "Joint image-video training"
    section v1.1.0 (April 2024)
        Enhanced CausalVideoVAE : "Improved temporal module"
        2+1D Diffusion Model : "Sequence parallelism"
        Extended Training : "Longer video generation"
    section v1.2.0 (May 2024)
        Unified CausalVideoVAE : "Combined temporal-spatial downsampling"
        3D Full Attention : "Better spatiotemporal modeling"
        Dynamic Training : "Arbitrary resolution and duration"
    section v1.3.0 (August 2024)
        WFVAE : "Wavelet frequency decomposition"
        Skiparse Attention : "Cost-efficient 3D attention"
        Prompt Refiner : "Enhanced text descriptions"
        Causal Cache : "Lossless inference"
```

Sources: 
- [docs/Report-v1.0.0.md](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md](docs/Report-v1.1.0.md)
- [docs/Report-v1.2.0.md](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)

## Video Compression Model Evolution

The video variational autoencoder (VAE) has evolved from a simple extension of image VAEs to a sophisticated model that efficiently handles video compression through wavelet frequency decomposition.

```mermaid
flowchart TD
    subgraph "v1.0.0"
        v1VAE["CausalVideoVAE"] -- "Tail Initialization" --> v1Init["SD2.1 Image VAE Weights"]
        v1VAE --> v1Conv["CausalConv3D"]
        v1VAE --> v1Comp["4×8×8 compression ratio"]
    end

    subgraph "v1.1.0"
        v2VAE["Enhanced CausalVideoVAE"] --> v2Temp["Improved Temporal Module"]
        v2Temp --> v2Conv["Conv + Temporal Avg Pool"]
        v2Temp --> v2Learn["Learnable weights"]
        v2VAE --> v2GAN["3D GAN Loss"]
        v2VAE --> v2Infer["Temporal rollback tiled convolution"]
    end

    subgraph "v1.2.0"
        v3VAE["Unified CausalVideoVAE"] --> v3Down["Unified downsampling"]
        v3Down --> v3Stride["stride=(2,2,2)"]
        v3VAE --> v3Init["Better SD2.1 weight inheritance"]
    end

    subgraph "v1.3.0"
        v4VAE["WFVAE"] --> v4Wave["Wavelet transform"]
        v4Wave --> v4Sub["Multiple frequency subbands"]
        v4VAE --> v4Cache["Causal Cache"]
        v4Cache --> v4Loss["Lossless temporal chunking"]
        v4VAE --> v4Layer["LayerNorm replaces GroupNorm"]
    end

    v1VAE --> v2VAE
    v2VAE --> v3VAE
    v3VAE --> v4VAE
```

Sources:
- [docs/Report-v1.0.0.md:52-70](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md:66-116](docs/Report-v1.1.0.md)
- [docs/Report-v1.2.0.md:30-86](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:31-101](docs/Report-v1.3.0.md)

### CausalVideoVAE (v1.0.0)

The initial VAE was designed to handle both images and videos in a unified framework:

- **Architecture**: Extended from Stable Diffusion's Image VAE with CausalConv3D replacing Conv2D
- **Initialization**: Used "tail initialization" method to inherit weights from the SD2.1 VAE
- **Compression**: Applied 4×8×8 spatial-temporal compression to videos
- **Key Feature**: Treated the first frame as an image, allowing for joint image-video training

### Enhanced CausalVideoVAE (v1.1.0)

This version focused on improving efficiency and quality:

- **Reduced Encoder Overhead**: Retained only the last two stages of CausalConv3D in the encoder
- **Enhanced Temporal Module**: Added convolution with learnable weights to better preserve high-frequency information
- **GAN Loss**: Introduced 3D GAN loss to address grid artifacts and retain details
- **Inference Optimization**: Implemented "temporal rollback tiled convolution" for efficient inference

### Unified Downsampling CausalVideoVAE (v1.2.0)

This version simplified the architecture while improving performance:

- **Unified Downsampling**: Merged temporal and spatial downsampling layers
- **Simultaneous Downsampling**: Used stride=(2,2,2) for joint spatial-temporal downsampling
- **Better Weight Inheritance**: Seamless inheritance from SD2.1 VAE due to simplified architecture
- **Improved Performance**: Better PSNR, SSIM, and LPIPS metrics compared to v1.1.0

### Wavelet Frequency VAE (WFVAE) (v1.3.0)

A completely redesigned VAE using wavelet decomposition:

- **Wavelet Transform**: Decomposed videos into multiple frequency subbands
- **Energy Concentration**: Most energy focused in low-frequency LLL subband
- **Efficient Structure**: Created a dedicated pathway for LLL subband energy transmission
- **Causal Cache**: Enabled lossless temporal block-wise inference
- **Normalization**: Replaced GroupNorm with LayerNorm for stable training

Sources:
- [docs/Report-v1.0.0.md:52-70](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md:66-116](docs/Report-v1.1.0.md)
- [docs/Report-v1.2.0.md:30-86](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:31-101](docs/Report-v1.3.0.md)

## Diffusion Model Evolution

The diffusion model has evolved from a 2+1D architecture to a more sophisticated 3D attention model, addressing the challenges of spatiotemporal modeling.

```mermaid
flowchart TD
    subgraph "v1.0.0/v1.1.0"
        dm1["2+1D Architecture"] --> spa1["Spatial Attention Block"]
        dm1 --> temp1["Temporal Attention Block"]
        dm1 --> limit1["Limited spatiotemporal modeling"]
    end

    subgraph "v1.2.0"
        dm2["3D Full Attention"] --> joint["Joint spatial-temporal attention"]
        dm2 --> seqpar["Sequence Parallelism"]
        seqpar --> gpudist["Distribute video across GPUs"]
        dm2 --> dynres["Dynamic Resolution/Duration"]
        dynres --> bucket["Bucket strategy"]
    end

    subgraph "v1.3.0"
        dm3["Skiparse Attention"] --> skip["Skip-Sparse blocks"]
        skip --> single["Single Skip"]
        skip --> group["Group Skip"]
        dm3 --> efficiency["Reduced computational cost"]
        efficiency --> perf["42s/step vs 100s/step at 93×720p"]
    end

    dm1 --> dm2
    dm2 --> dm3
```

Sources:
- [docs/Report-v1.0.0.md:82-93](docs/Report-v1.0.0.md)
- [docs/Report-v1.1.0.md:159-188](docs/Report-v1.1.0.md)
- [docs/Report-v1.2.0.md:87-142](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:209-340](docs/Report-v1.3.0.md)

### 2+1D Architecture (v1.0.0 and v1.1.0)

The initial diffusion model used a 2+1D architecture:

- **Structure**: Alternating spatial attention and temporal attention blocks
- **Spatial Blocks**: Processed each frame independently
- **Temporal Blocks**: Processed each spatial position across frames
- **Limitation**: Could not simultaneously process spatial and temporal dimensions

### 3D Full Attention (v1.2.0)

A major architectural shift to better capture spatiotemporal relationships:

- **Joint Processing**: Full attention across spatial and temporal dimensions
- **Patch Embedding**: Downsampled spatial dimensions by a factor of 2
- **Sequence Flattening**: Flattened video into a one-dimensional sequence
- **Text Encoder**: Replaced T5-XXL with mT5-XXL for multilingual support
- **Rotary Positional Encoding**: Added RoPE for better position awareness

### Sequence Parallelism (v1.2.0)

To handle the high computational demands of 3D full attention:

- **GPU Distribution**: Allocated videos across multiple GPUs
- **Parallel Processing**: 8 GPU setup achieved ~3200 steps/day vs 850 steps/day without parallelism
- **Inference Acceleration**: 93×720p generation in 450s (8 GPUs) vs 3400s (1 GPU)

### Dynamic Resolution and Duration (v1.2.0 - v1.3.0)

Enabling flexible video generation:

- **Bucket Strategy**: Grouped similar-sized data to avoid padding inefficiency
- **Sort and Group**: Organized by frame count first, then resolution
- **Progressive Training**: Started with smaller resolutions/durations, then scaled up

### Skiparse Attention (v1.3.0)

An innovative approach to reduce the computational cost while maintaining performance:

- **Alternating Skip-Gather Methods**: Single Skip and Group Skip
- **Single Skip**: Organized tokens at positions [0, k, 2k, ...], [1, k+1, 2k+1, ...], etc.
- **Group Skip**: Grouped adjacent tokens and connected them with other groups
- **Performance Improvement**: Reduced training time to 42s/step at 93×720p and 8s/step at 93×480p
- **Average Attention Distance**: Better than 2+1D and Skip+Window attention approaches

Sources:
- [docs/Report-v1.2.0.md:87-142](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:209-340](docs/Report-v1.3.0.md)

## Image-to-Video Capabilities

Starting from v1.2.0, the system introduced image-to-video generation through an inpainting approach.

```mermaid
flowchart TD
    subgraph "Model Components"
        inpaintModel["OpenSoraInpaint_v1_3"] --> maskedVideo["Masked video input"]
        inpaintModel --> mask["Mask input"]
        inpaintModel --> origNoise["Original noise"]
    end

    subgraph "Mask Types"
        maskProcessor["MaskProcessor"] --> t2iv["t2iv: All frames masked"]
        maskProcessor --> i2v["i2v: Keep first frame"]
        maskProcessor --> transition["transition: Keep first & last frames"]
        maskProcessor --> continuation["continuation: Keep first N frames"]
        maskProcessor --> clear["clear: No masking"]
        maskProcessor --> random["random_temporal: Random frame selection"]
    end

    subgraph "Implementation"
        inpaintPipeline["OpenSoraInpaintPipeline"] --> processMask["Create & process mask"]
        inpaintPipeline --> encodeVAE["Encode with VAE"]
        inpaintPipeline --> diffusion["Diffusion process"]
        inpaintPipeline --> noiseInj["Optional noise injection"]
    end

    inpaintModel --> inpaintPipeline
    maskProcessor --> inpaintPipeline
```

Sources:
- [docs/Report-v1.2.0.md:162-185](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:372-436](docs/Report-v1.3.0.md)
- [opensora/utils/mask_utils.py:20-144](opensora/utils/mask_utils.py)
- [opensora/sample/pipeline_inpaint.py:86-290](opensora/sample/pipeline_inpaint.py)

### Inpainting Architecture (v1.2.0)

The initial image-to-video model used a frame-level inpainting approach:

- **Architecture**: Based on Stable Diffusion Inpainting Model
- **Inputs**: Original noise, masked video, and mask
- **Model Adaptation**: Modified the denoiser's `conv in` layer

### Enhanced Inpainting (v1.3.0)

The v1.3.0 release expanded the inpainting capabilities:

- **New Mask Types**: Added all-1 and all-0 masks, bringing the total to six mask types
- **Progressive Training Strategy**: Started with simpler tasks (random masks) before advancing to more complex ones
- **Mask Processing**: Implemented `MaskProcessor` and `MaskCompressor` classes
- **Noise Injection**: Added controlled noise to conditional images to enhance motion
- **Removed Semantic Adapter**: Found minimal impact on video quality

The six mask types include:
1. **t2iv**: All frames masked (text-to-video)
2. **i2v**: Only first frame retained (image-to-video)
3. **transition**: First and last frames retained
4. **continuation**: First N frames retained
5. **clear**: No masking
6. **random_temporal**: Random frame selection

Sources:
- [opensora/utils/mask_utils.py:20-144](opensora/utils/mask_utils.py)
- [opensora/sample/pipeline_inpaint.py:86-290](opensora/sample/pipeline_inpaint.py)
- [docs/Report-v1.3.0.md:372-436](docs/Report-v1.3.0.md)

## Additional Innovations

Several other key innovations were introduced in later versions that significantly improved the system's capabilities.

### Prompt Refiner (v1.3.0)

To address the mismatch between user inputs and training data annotations:

- **Purpose**: Convert short user prompts to dense, descriptive captions
- **Implementation**: Fine-tuned LLaMa 3.1 with LoRA
- **Training Data**: Categorized captions from COCO, DiffusionDB, JourneyDB, etc.
- **Performance**: Completed training in 30 minutes on a single H100

### Causal Cache (v1.3.0)

Enabling efficient processing of long videos:

- **Purpose**: Lossless temporal block-wise inference
- **Implementation**: Cached information from previous frames for temporal convolution
- **Process**:
  - Initial chunk: Use causal padding and cache last frames
  - Subsequent chunks: Concatenate cached information from previous chunk
- **Benefit**: Constant memory usage regardless of video length

### Data Quality Improvements (v1.3.0)

A comprehensive filtering pipeline was developed to ensure high-quality data:

- **Jump Cut Detection**: Used LPIPS to identify scene changes
- **OCR Filtering**: Detected and processed videos with subtitles
- **Aesthetic Evaluation**: Used Laion aesthetic predictor
- **Video Quality Assessment**: Applied DOVER for technical quality scoring
- **Caption Generation**: Used QWen2-VL-7B for detailed video annotations

Sources:
- [docs/Report-v1.3.0.md:91-101](docs/Report-v1.3.0.md)
- [docs/Report-v1.3.0.md:107-129](docs/Report-v1.3.0.md)
- [docs/Report-v1.3.0.md:132-203](docs/Report-v1.3.0.md)

## Performance Comparison

The evolution of the model architecture has led to significant performance improvements across versions.

### VAE Performance Metrics

| Model | Compression Ratio | PSNR↑ | SSIM↑ | LPIPS↓ | Encode Time (33×256×256) |
|---|---|---|---|---|---|
| Open-Sora Plan v1.1.0 | 4x8x8 | 30.26 | 0.8597 | 0.0551 | 0.104s |
| Open-Sora Plan v1.2.0 | 4x8x8 | 31.16 | 0.8694 | 0.0586 | 0.102s |
| WFVAE-S (v1.3.0) | 4x8x8 | 30.579 | N/A | 0.044 | N/A |
| WFVAE-S (8-dim, v1.3.0) | 8x8x8 | 31.764 | N/A | 0.050 | N/A |

### Attention Mechanism Efficiency

| Attention Type | 93×720p Speed | Average Attention Distance |
|---|---|---|
| 2+1D (v1.0.0, v1.1.0) | N/A | 1.957 |
| Full 3D (v1.2.0) | 100s/step | 1.000 |
| Skiparse k=4 (v1.3.0) | 42s/step | 1.563 |

Sources:
- [docs/Report-v1.2.0.md:54-86](docs/Report-v1.2.0.md)
- [docs/Report-v1.2.0.md:98-106](docs/Report-v1.2.0.md)
- [docs/Report-v1.3.0.md:80-89](docs/Report-v1.3.0.md)
- [docs/Report-v1.3.0.md:309-340](docs/Report-v1.3.0.md)

## System Integration

The model architecture innovations are integrated into a cohesive pipeline system for both training and inference.

```mermaid
classDiagram
    class OpenSoraPipeline {
        +vae: AutoencoderKL
        +text_encoder: T5EncoderModel
        +tokenizer: MT5Tokenizer
        +transformer: OpenSoraT2V_v1_3
        +scheduler: DDPMScheduler
        +text_encoder_2: CLIPTextModelWithProjection
        +tokenizer_2: CLIPTokenizer
        +__call__(prompt, num_frames, height, width)
    }
    
    class OpenSoraInpaintPipeline {
        +vae: AutoencoderKL
        +text_encoder: T5EncoderModel
        +tokenizer: MT5Tokenizer
        +transformer: OpenSoraInpaint_v1_3
        +scheduler: DDPMScheduler
        +mask_processor: MaskProcessor
        +mask_compressor: MaskCompressor
        +noise_adder: GaussianNoiseAdder
        +__call__(conditional_pixel_values_path, mask_type, prompt)
    }
    
    class MaskProcessor {
        +mask_generators: Dict
        +get_mask(mask_generator_type, num_frames, height, width)
        +__call__(pixel_values, mask_type)
    }
    
    class OpenSoraT2V_v1_3 {
        +forward(latent_model_input, prompt_embeds, ...)
    }
    
    class OpenSoraInpaint_v1_3 {
        +forward(latent_model_input, prompt_embeds, masked_model_input, mask, ...)
    }
    
    OpenSoraPipeline <|-- OpenSoraInpaintPipeline
    OpenSoraInpaintPipeline --> MaskProcessor
    OpenSoraPipeline --> OpenSoraT2V_v1_3
    OpenSoraInpaintPipeline --> OpenSoraInpaint_v1_3
```

Sources:
- [opensora/sample/pipeline_inpaint.py:86-290](opensora/sample/pipeline_inpaint.py)
- [opensora/utils/sample_utils.py:82-164](opensora/utils/sample_utils.py)
- [opensora/utils/mask_utils.py:20-144](opensora/utils/mask_utils.py)

## Conclusion

The Open-Sora-Plan model architecture has evolved significantly from v1.0.0 to v1.3.0, with each version introducing important innovations:

1. **VAE Evolution**: From CausalVideoVAE to WFVAE, improving compression efficiency and quality
2. **Attention Mechanisms**: From 2+1D to 3D Full Attention to Skiparse Attention, improving spatiotemporal modeling while reducing computational cost
3. **Training Techniques**: Introduction of sequence parallelism and dynamic resolution/duration handling
4. **Additional Components**: Prompt refiner, causal cache, and comprehensive data quality improvements
5. **Image-to-Video Capabilities**: Enhanced inpainting architecture with multiple mask types

These architectural advancements have collectively improved the system's ability to generate high-quality videos from text and image inputs while making efficient use of computational resources.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Prompt_Refiner.md](docs/Prompt_Refiner.md)
- [opensora/models/diffusion/__init__.py](opensora/models/diffusion/__init__.py)
- [opensora/models/prompt_refiner/inference.py](opensora/models/prompt_refiner/inference.py)
- [opensora/models/prompt_refiner/merge.py](opensora/models/prompt_refiner/merge.py)
- [opensora/models/prompt_refiner/train.py](opensora/models/prompt_refiner/train.py)
- [opensora/sample/sample.py](opensora/sample/sample.py)

</details>



This page provides an overview of the main components that make up the Open-Sora-Plan video generation system. These core components work together to enable high-quality text-to-video and image-to-video generation. For detailed information about each component, please refer to the dedicated subpages: [Variational Autoencoders](#3.1), [Diffusion Models](#3.2), and [Prompt Refiner](#3.3).

## System Components Overview

The Open-Sora-Plan system consists of three primary core components that work together to generate videos:

```mermaid
graph TD
    subgraph "Core Components"
        VAE["Variational Autoencoders<br>(WFVAE, CausalVideoVAE)"]
        DM["Diffusion Models<br>(OpenSora_v1_3_models)"]
        PR["Prompt Refiner<br>(LLaMA-based)"]
        
        VAE --> |"encode/decode"| LR["Latent Representation"]
        DM --> |"generate"| LR
        PR --> |"enhance"| TP["Text Prompts"]
        TP --> DM
    end
    
    subgraph "Inputs"
        Text["Text Input"]
        Image["Image Input<br>(optional)"]
    end
    
    subgraph "Output"
        Video["Generated Video"]
    end
    
    Text --> PR
    Text --> TP
    Image --> VAE
    LR --> VAE
    VAE --> Video
```

Sources: [README.md:17-85]()

## Component Roles and Interactions

The three core components fulfill specific roles in the video generation pipeline:

| Component | Primary Role | Input | Output |
|-----------|--------------|-------|--------|
| Variational Autoencoder | Compresses and decompresses video data | Video frames or generated latents | Latent representation or video frames |
| Diffusion Model | Generates video content in latent space | Text embeddings and/or image latents | Latent representation of video |
| Prompt Refiner | Enhances text prompts for better generation | Simple text prompt | Detailed, dynamic text description |

Sources: [README.md:59-67]()

## Variational Autoencoders (VAE)

The VAE component serves as both the entry and exit point in the video generation pipeline. During training, it compresses raw video frames into a compact latent representation. During inference, it decodes the generated latent representation back into pixel space as the final video output.

Open-Sora-Plan uses two primary VAE architectures:
- **WFVAE (Wavelet Frequency VAE)** - The latest model used in v1.3
- **CausalVideoVAE** - Used in earlier versions (v1.0-v1.2)

Both models support tiling for memory efficiency and can handle variable-length inputs.

```mermaid
classDiagram
    class WFVAEModel {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    class VAEInterface {
        <<interface>>
        +encode()
        +decode()
        +enable_tiling()
    }
    
    class CausalVideoVAE {
        +encode(x)
        +decode(z)
        +enable_tiling(use_tiling)
    }
    
    VAEInterface <|.. WFVAEModel
    VAEInterface <|.. CausalVideoVAE
```

For detailed information about the VAE models, see the [Variational Autoencoders](#3.1) page.

Sources: [README.md:89-93]()

## Diffusion Models

The diffusion model is the core generative component that creates video content in latent space. It takes text embeddings (and optionally image latents for image-to-video generation) as input and produces a latent representation of a video matching the description.

Open-Sora-Plan uses a diffusion model architecture that has evolved across versions:
- v1.0-v1.1: 2+1D architecture
- v1.2: 3D full attention
- v1.3: Skiparse attention with improved efficiency

```mermaid
classDiagram
    class OpenSoraDiffusionModel {
        +forward(latent_model_input, prompt_embeds, ...)
    }
    
    class Diffusion_models {
        +OpenSora_v1_3_models
        +OpenSoraInpaint_v1_3_models
    }
    
    class Diffusion_models_class {
        +OpenSora_v1_3_models_class
        +OpenSoraInpaint_v1_3_models_class
    }
    
    Diffusion_models_class <|-- OpenSoraDiffusionModel
    Diffusion_models_class --> Diffusion_models
```

For detailed information about the diffusion models, see the [Diffusion Models](#3.2) page.

Sources: [opensora/models/diffusion/__init__.py:1-14]()

## Prompt Refiner

The prompt refiner is a key component that enhances simple text prompts into more detailed, action-oriented descriptions to improve video generation quality. It uses a fine-tuned LLaMA-based model to transform basic prompts into rich descriptions that better guide the diffusion model.

```mermaid
sequenceDiagram
    participant User
    participant PR as "OpenSoraCaptionRefiner"
    participant T2V as "Text-to-Video Pipeline"
    
    User->>PR: Simple prompt<br>("a dog is running")
    Note over PR: Template application<br>Refine to include subject,<br>action, scene, camera
    PR->>T2V: Enhanced prompt<br>("A playful golden retriever running<br>through a sunlit meadow with<br>wildflowers, captured in slow motion...")
    T2V->>User: High-quality video matching<br>the detailed description
```

The prompt refiner works by:
1. Taking a simple prompt as input
2. Applying a template that requests specific details
3. Processing through the LLM
4. Returning a more detailed, dynamic description

Sources: [opensora/models/prompt_refiner/inference.py:6-25](), [opensora/sample/sample.py:34-37](), [docs/Prompt_Refiner.md:1-56]()

## Component Integration in the Inference Pipeline

During inference, these components work together in a specific sequence:

```mermaid
flowchart TD
    subgraph "Inference Pipeline"
        direction LR
        
        Start["User Input<br>(Text/Image)"]
        
        subgraph "Processing"
            PR["Prompt Refiner"]
            TE["Text Encoder"]
            DM["Diffusion Model"]
            VAE_D["VAE Decoder"]
            EV["Video Enhancement<br>(Optional)"]
        end
        
        End["Final Video Output"]
        
        Start -->|"Text prompt"| PR
        PR -->|"Enhanced text"| TE
        TE -->|"Text embeddings"| DM
        Start -->|"Image (optional)"| IM["Image Preprocessing"]
        IM --> VAE_E["VAE Encoder"]
        VAE_E -->|"Image latents"| DM
        
        DM -->|"Generated latents"| VAE_D
        VAE_D -->|"Raw video"| EV
        EV --> End
        VAE_D --> End
    end
```

This integration is facilitated by the sample module, which coordinates the components during inference.

Sources: [opensora/sample/sample.py:1-42]()

## Memory Optimizations

The core components include built-in memory optimization techniques to allow running on consumer hardware:

- **VAE Tiling**: Processes large inputs in smaller chunks
- **Model Offloading**: Can move models to CPU when not in use
- **Graduated Precision**: Components can operate in mixed precision

```mermaid
graph TD
    subgraph "Memory Optimization Techniques"
        VAE_T["VAE Tiling<br>vae.enable_tiling()"]
        CPU_O["CPU Offloading<br>enable_model_cpu_offload()"]
        SEQ_O["Sequential Offloading<br>enable_sequential_cpu_offload()"]
        MEM_FLAG["Memory Flag<br>--save_memory"]
    end
    
    MEM_FLAG --> VAE_T
    MEM_FLAG --> CPU_O
    MEM_FLAG --> SEQ_O
```

These optimizations can be activated through command line flags, allowing the model to run on GPUs with as little as 24GB VRAM.

Sources: [README.md:168-179]()

---

# Page: Variational Autoencoders

# Variational Autoencoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/models/causalvideovae/model/modules/conv.py](opensora/models/causalvideovae/model/modules/conv.py)
- [opensora/models/causalvideovae/model/modules/updownsample.py](opensora/models/causalvideovae/model/modules/updownsample.py)
- [opensora/models/causalvideovae/model/modules/wavelet.py](opensora/models/causalvideovae/model/modules/wavelet.py)
- [opensora/models/causalvideovae/model/vae/__init__.py](opensora/models/causalvideovae/model/vae/__init__.py)
- [opensora/models/causalvideovae/model/vae/modeling_causalvae.py](opensora/models/causalvideovae/model/vae/modeling_causalvae.py)
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py](opensora/models/causalvideovae/model/vae/modeling_wfvae.py)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/train/train_causalvae.py](opensora/train/train_causalvae.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [scripts/causalvae/rec_video.sh](scripts/causalvae/rec_video.sh)
- [scripts/causalvae/train.sh](scripts/causalvae/train.sh)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)

</details>



This page documents the Variational Autoencoder (VAE) components in the Open-Sora-Plan system. VAEs serve as compression and decompression modules that transform videos between pixel space and a compact latent representation that the diffusion models work with. For information about diffusion models that use these VAE latents, see [Diffusion Models](#3.2).

## 1. Overview and Role in System

Variational Autoencoders are essential components in the Open-Sora-Plan architecture, serving as efficient compression models that reduce the dimensionality of video data before processing by diffusion models. The system has evolved from using a traditional CausalVideoVAE in earlier versions to the more advanced Wavelet Frequency VAE (WFVAE) in recent releases.

```mermaid
flowchart LR
    subgraph "Video Processing Pipeline"
        Input["Input Video"] --> VAE_E["VAE Encoder"]
        VAE_E --> LatentSpace["Latent Representation"]
        LatentSpace --> DM["Diffusion Model"]
        DM --> LatentOutput["Output Latents"]
        LatentOutput --> VAE_D["VAE Decoder"]
        VAE_D --> Output["Output Video"]
    end

    subgraph "VAE Models"
        CV["CausalVideoVAE"]
        WF["WFVAE (Wavelet Frequency)"]
    end

    CV -.-> VAE_E
    WF --> VAE_E
    CV -.-> VAE_D
    WF --> VAE_D

    classDef current fill:#fff,stroke:#333,stroke-width:2px
    classDef legacy fill:#fff,stroke:#333,stroke-dasharray: 5 5
    class WF current
    class CV legacy
```

Sources:
- [docs/Report-v1.3.0.md:31-51]()
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:32-108]()
- [opensora/models/causalvideovae/model/vae/modeling_causalvae.py:22-149]()

## 2. WFVAE (Wavelet Frequency VAE)

The Wavelet Frequency VAE (WFVAE) was introduced in version 1.3.0 as a significant improvement over previous VAE models, offering better compression efficiency, reduced computational costs, and improved reconstructed video quality.

### 2.1 Core Concept and Advantages

WFVAE decomposes video into several sub-bands using wavelet transforms, naturally capturing information across different frequency domains. This approach leads to more efficient and robust VAE learning, with specific benefits:

- Lower computational cost through efficient handling of frequency components
- Improved reconstruction quality, particularly for spatial-temporal features
- Native support for lossless temporal block-wise inference via the Causal Cache mechanism
- Reduced memory consumption and inference time

Sources:
- [docs/Report-v1.3.0.md:31-51]()
- [docs/Report-v1.3.0.md:97-108]()

### 2.2 Model Architecture

The WFVAE model consists of an encoder and decoder with several specialized components for wavelet transform processing:

```mermaid
flowchart TD
    subgraph "WFVAE Architecture"
        Input["Input Video"] --> WaveletTransform["Wavelet Transform (HaarWaveletTransform3D)"]
        WaveletTransform --> Subbands["Frequency Subbands"]
        Subbands --> Encoder["Encoder Network"]
        Encoder --> Posterior["Posterior Distribution"]
        Posterior --> Latent["Latent Representation"]
        Latent --> Decoder["Decoder Network"]
        Decoder --> IWaveletTransform["Inverse Wavelet Transform"]
        IWaveletTransform --> Output["Reconstructed Video"]
    end

    subgraph "Energy Flow"
        LLL["LLL (Low Frequency)"]
        L1["L1 Coefficients"]
        L2["L2 Coefficients"]
        LLL --> L1
        L1 --> L2
        L2 --> Decoder
    end

    subgraph "Causal Cache"
        CC1["Temporal Frame Buffer"]
        CC2["Preserved Context"]
        CC1 <--> CC2
    end

    Encoder --> CC1
    CC2 --> Decoder
```

The `WFVAEModel` is defined in [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:316-525]() and includes:

1. An Encoder ([opensora/models/causalvideovae/model/vae/modeling_wfvae.py:34-151]()) that:
   - Takes input videos and performs wavelet transform
   - Processes wavelet coefficients through CNN blocks
   - Produces the parameters of a posterior distribution

2. A Decoder ([opensora/models/causalvideovae/model/vae/modeling_wfvae.py:153-312]()) that:
   - Takes sampled latent vectors 
   - Reconstructs the wavelet coefficients
   - Applies inverse wavelet transform to produce the output video

3. Causal Cache mechanism for efficient inference:
   - Preserves temporal context between processing chunks
   - Enables lossless processing of arbitrarily long videos in smaller chunks

Sources:
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:316-525]()
- [docs/Report-v1.3.0.md:35-41]()
- [docs/Report-v1.3.0.md:97-108]()

### 2.3 Wavelet Transform

The core innovation of WFVAE is its use of wavelet transforms for decomposing videos into frequency sub-bands. This is implemented through `HaarWaveletTransform3D` and `InverseHaarWaveletTransform3D` classes:

```mermaid
flowchart LR
    subgraph "Wavelet Decomposition"
        direction TB
        Input["Input Video"] --> Transform["HaarWaveletTransform3D"]
        Transform --> LowLowLow["LLL (Low Freq)"]
        Transform --> LowLowHigh["LLH"]
        Transform --> LowHighLow["LHL"]
        Transform --> LowHighHigh["LHH"]
        Transform --> HighLowLow["HLL"]
        Transform --> HighLowHigh["HLH"]
        Transform --> HighHighLow["HHL"]
        Transform --> HighHighHigh["HHH (High Freq)"]
    end

    subgraph "Energy Distribution"
        Bands["8 Wavelet Subbands"] --> Energy["Energy Concentration"]
        Energy --> |"Most energy in"| Low["Low Frequency (LLL)"]
        Energy --> |"Less energy in"| High["Higher Frequency Bands"]
    end

    subgraph "Reconstruction"
        AllBands["All Subbands"] --> InvTransform["InverseHaarWaveletTransform3D"]
        InvTransform --> OutputVideo["Reconstructed Video"]
    end
```

Key implementation points:
- Haar wavelets are used for their computational efficiency
- The transform generates 8 subbands with different frequency characteristics
- Energy is concentrated in low-frequency bands (LLL)
- A special "highway" path is created for low-frequency information

Sources:
- [opensora/models/causalvideovae/model/modules/wavelet.py:15-107]()
- [opensora/models/causalvideovae/model/modules/wavelet.py:109-224]()
- [docs/Report-v1.3.0.md:42-51]()

### 2.4 Causal Cache Mechanism

To address the issue of tiling and enable efficient processing of long videos, WFVAE introduced a Causal Cache mechanism:

```mermaid
flowchart LR
    subgraph "Causal Cache Operation"
        direction TB
        Video["Long Video"] --> Chunks["Temporal Chunks"]
        Chunks --> ProcessChunk["Process Current Chunk"]
        ProcessChunk --> CacheContext["Cache Boundary Frames"]
        CacheContext --> NextChunk["Process Next Chunk"]
        CachedFrames["Previously Cached Frames"] --> NextChunk
    end

    subgraph "Implementation"
        Cache["causal_cached Deque"] --> StoreFrames["Store Context Frames"]
        StoreFrames --> ConvOp["CausalConv3d Operations"]
        ConvOp --> LosslessInference["Lossless Inference"]
    end
```

The Causal Cache mechanism:
- Replaces GroupNorm with LayerNorm for consistency across chunks
- Caches information from previous frames to maintain continuity
- Uses properties of CausalConv3D for lossless temporal chunking
- Is implemented through a deque data structure that stores boundary frames

Sources:
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:386-388]()
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:398-419]()
- [opensora/models/causalvideovae/model/modules/conv.py:53-110]()
- [docs/Report-v1.3.0.md:97-107]()

## 3. Original CausalVideoVAE

The CausalVideoVAE was the original VAE architecture used in earlier versions of Open-Sora-Plan. While now largely superseded by WFVAE, understanding its structure provides context for the project's evolution.

### 3.1 Architecture

The CausalVideoVAE follows a more traditional VAE design:

```mermaid
flowchart TD
    subgraph "CausalVideoVAE Architecture"
        Input["Input Video"] --> Encoder["Encoder"]
        Encoder --> QuantConv["Quant Conv (optional)"]
        QuantConv --> Posterior["Posterior Distribution"]
        Posterior --> Latent["Latent Vector"]
        Latent --> PostQuantConv["Post Quant Conv (optional)"]
        PostQuantConv --> Decoder["Decoder"]
        Decoder --> Output["Reconstructed Video"]
    end

    subgraph "Encoder Modules"
        EncConvIn["Conv Input Layer"] --> EncBlocks["Resnet Blocks"]
        EncBlocks --> EncDownsample["Spatial/Temporal Downsampling"]
        EncDownsample --> EncMid["Mid Blocks"]
        EncMid --> EncOut["Output Layer"]
    end

    subgraph "Decoder Modules"
        DecConvIn["Conv Input Layer"] --> DecMid["Mid Blocks"]
        DecMid --> DecBlocks["Resnet Blocks"]
        DecBlocks --> DecUpsample["Spatial/Temporal Upsampling"]
        DecUpsample --> DecOut["Output Layer"]
    end
```

Key characteristics:
- Multi-resolution architecture with progressive downsampling/upsampling
- Separate handling of spatial and temporal dimensions
- Optional quantization layers between encoder/latents and latents/decoder
- Attention blocks at specified resolutions
- Extensive use of residual connections

Sources:
- [opensora/models/causalvideovae/model/vae/modeling_causalvae.py:22-149]()
- [opensora/models/causalvideovae/model/vae/modeling_causalvae.py:151-270]()
- [opensora/models/causalvideovae/model/vae/modeling_causalvae.py:272-636]()

## 4. Comparison and Performance

WFVAE offers significant improvements over the original CausalVideoVAE in several aspects:

| Aspect | CausalVideoVAE | WFVAE |
|--------|----------------|-------|
| Parameter Count | 94M (encoder) + 144M (decoder) | 38M (encoder) + 108M (decoder) |
| PSNR | 30.311 | 30.579 (4-dim) / 31.764 (8-dim) |
| LPIPS | 0.043 | 0.044 (4-dim) / 0.050 (8-dim) |
| Memory Efficiency | Lower | Higher |
| Inference Speed | Slower with tiling | Faster with causal cache |
| Long Video Support | Limited by tiling artifacts | Better with lossless inference |

The WFVAE model achieves these improvements through:
- More efficient parameter usage (about 60% smaller than the original VAE)
- Direct energy pathway for low-frequency components
- Causal cache mechanism for processing long videos
- Layer normalization instead of group normalization for consistency

Sources:
- [docs/Report-v1.3.0.md:58-91]()
- [docs/Report-v1.3.0.md:97-107]()

## 5. Training and Usage

### 5.1 Training Process

The VAE models in Open-Sora-Plan are trained using a combination of reconstruction losses and adversarial training:

```mermaid
flowchart TD
    subgraph "VAE Training Pipeline"
        VideoData["Training Video Dataset"] --> Preprocessing["Video Preprocessing"]
        Preprocessing --> Loader["DataLoader"]
        Loader --> TrainingLoop["Training Loop"]
        TrainingLoop --> UpdateEncoder["Update Encoder"]
        TrainingLoop --> UpdateDecoder["Update Decoder"]
        TrainingLoop --> UpdateDiscriminator["Update Discriminator"]
        EMA["EMA Model Updates"] --> Validation["Validation"]
        Validation --> Metrics["PSNR/LPIPS Metrics"]
        Metrics --> Checkpoint["Save Checkpoint"]
    end
```

Key training details:
- Uses reconstruction loss (L1/L2) combined with perceptual and adversarial losses
- Can optionally freeze the encoder during training
- Employs EMA (Exponential Moving Average) for stable checkpoints
- Uses LPIPS for perceptual quality evaluation
- Can use wavelet-specific loss terms for WFVAE

Training command example:
```
torchrun --nnodes=1 --nproc_per_node=8 opensora/train/train_causalvae.py \
    --model_name WFVAE \
    --model_config wfvae_config.json \
    --resolution 256 \
    --num_frames 25 \
    --batch_size 1 \
    --perceptual_weight 1.0 \
    --wavelet_loss \
    --wavelet_weight 0.1
```

Sources:
- [opensora/train/train_causalvae.py:210-568]()
- [scripts/causalvae/train.sh:15-47]()

### 5.2 Inference and Integration

To use the VAE models for inference, the system provides several mechanisms:

```mermaid
flowchart LR
    subgraph "Inference Patterns"
        Video["Input Video/Image"] --> Encoder["VAE Encoder"]
        Encoder --> Latents["Latent Representation"]
        Latents --> DiffModel["Diffusion Model"]
        DiffModel --> GeneratedLatents["Generated Latents"]
        GeneratedLatents --> Decoder["VAE Decoder"]
        Decoder --> Output["Output Video/Image"]
    end

    subgraph "Tiling Options"
        LargeInput["Large Input"] --> EnableTiling["Enable Tiling"]
        EnableTiling --> ChunkedProcessing["Chunked Processing"]
        ChunkedProcessing --> |"With artifacts"| TilingOutput["Tiled Output"]

        LargeInput --> EnableCausalCache["Enable Causal Cache"]
        EnableCausalCache --> TemporalChunking["Temporal Chunking"]
        TemporalChunking --> |"Lossless"| CachedOutput["Cached Output"]
    end
```

Usage patterns:
1. For encoding:
   ```python
   # For normal encoding
   latents = vae.encode(video_tensor).sample()
   
   # For chunked encoding of long videos
   vae.enable_tiling()
   latents = vae.encode(long_video_tensor).sample()
   ```

2. For decoding:
   ```python
   # For normal decoding
   reconstructed_video = vae.decode(latents)
   
   # For chunked decoding with causal cache
   vae.enable_tiling()
   reconstructed_video = vae.decode(latents)
   ```

Sources:
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:432-462]()
- [opensora/models/causalvideovae/model/vae/modeling_wfvae.py:464-502]()
- [opensora/utils/sample_utils.py:80-164]()
- [scripts/causalvae/rec_video.sh:1-12]()

## 6. Integration with Diffusion Models

The VAE models are key components in the Open-Sora-Plan's text-to-video and image-to-video generation pipelines:

```mermaid
flowchart LR
    subgraph "Text-to-Video Pipeline"
        TextPrompt["Text Prompt"] --> TextEncoder["Text Encoder"]
        TextEncoder --> TextEmbeddings["Text Embeddings"]
        TextEmbeddings --> DiffusionModel["Diffusion Model"]
        RandomNoise["Random Noise"] --> DiffusionModel
        DiffusionModel --> GeneratedLatents["Generated Latents"]
        GeneratedLatents --> VAEDecoder["VAE Decoder"]
        VAEDecoder --> GeneratedVideo["Generated Video"]
    end

    subgraph "Image-to-Video Pipeline"
        ImageInput["Input Image"] --> VAEEncoder["VAE Encoder"]
        VAEEncoder --> ImageLatents["Image Latents"]
        TextPrompt2["Text Prompt"] --> TextEncoder2["Text Encoder"]
        TextEncoder2 --> TextEmbeddings2["Text Embeddings"]
        ImageLatents --> MaskProcessor["Mask Processor"]
        MaskProcessor --> MaskedLatents["Masked Latents"]
        MaskedLatents --> DiffusionModel2["Inpainting Diffusion Model"]
        TextEmbeddings2 --> DiffusionModel2
        DiffusionModel2 --> GeneratedLatents2["Generated Latents"]
        GeneratedLatents2 --> VAEDecoder2["VAE Decoder"]
        VAEDecoder2 --> GeneratedVideo2["Generated Video"]
    end
```

In the pipeline implementations:
- Text-to-video generation uses a standard diffusion-to-VAE pipeline
- Image-to-video uses the VAE to encode input images and decode generated videos
- The masking process in image-to-video uses specialized mask compression via `MaskCompressor`
- The VAE latents serve as the working space for all diffusion operations

Sources:
- [opensora/sample/pipeline_inpaint.py:87-615]()
- [opensora/utils/mask_utils.py:168-189]()
- [opensora/utils/sample_utils.py:80-164]()
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh:1-28]()

## 7. Conclusion

The Variational Autoencoders in Open-Sora-Plan have evolved significantly, with the WFVAE representing a major advancement in efficiency and performance. The wavelet-based approach combined with the causal cache mechanism provides an elegant solution to the challenges of processing high-resolution, long videos with limited computational resources.

For developers working with this codebase, understanding the VAE components is essential as they form the foundation of both the training process and the inference pipeline, converting between pixel space and the latent space where diffusion models operate.

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [opensora/models/diffusion/__init__.py](opensora/models/diffusion/__init__.py)
- [opensora/models/frame_interpolation/interpolation.py](opensora/models/frame_interpolation/interpolation.py)
- [opensora/sample/sample.py](opensora/sample/sample.py)

</details>



This page documents the diffusion models used in Open-Sora-Plan, which are the core generative components responsible for transforming random noise into structured video content in latent space. For information about the VAE models that handle encoding and decoding between pixel space and latent space, see [Variational Autoencoders](#3.1). For details on how prompts are refined before being fed to the diffusion model, see [Prompt Refiner](#3.3).

## Purpose and Architecture

Diffusion models in Open-Sora-Plan serve as the primary generative components that:

1. Transform noise into structured video content in latent space
2. Integrate conditioning signals from text embeddings (text-to-video) 
3. Support conditioning from initial image frames (image-to-video/inpainting)

### Diffusion Model Architecture

```mermaid
graph TD
    subgraph "Diffusion Model Core Architecture"
        NI["Noisy Latent Input"] --> UNet["3D U-Net Backbone"]
        TE["Text Embeddings"] --> CA["Cross-Attention"]
        TS["Timestep Embedding"] --> UNet
        CA --> UNet
        UNet --> LP["Noise Prediction"]
        LP --> DS["Denoising Step"]
        DS --> OL["Output Latent"]
    end
```

Sources: `opensora/models/diffusion/__init__.py`

### Model Evolution

The diffusion model architecture has evolved significantly through multiple versions:

```mermaid
flowchart LR
    subgraph "v1.0.0"
        V10["2+1D Architecture:
        Separate spatial & temporal attention"]
    end
    
    subgraph "v1.1.0"
        V11["2+1D Improved:
        Enhanced temporal module"]
    end
    
    subgraph "v1.2.0"
        V12["3D Full Attention:
        Joint spatiotemporal attention
        Sequence parallelism"]
    end
    
    subgraph "v1.3.0"
        V13["Skiparse Attention:
        Efficient attention mechanism
        Causal cache optimization"]
    end
    
    V10 --> V11 --> V12 --> V13
```

Sources: System architecture overview

## Implementation Structure

The diffusion models are organized in the codebase through a registration system:

```mermaid
graph TD
    INIT["models/diffusion/__init__.py"] --> OS_V13["opensora_v1_3/modeling_opensora.py"]
    INIT --> OSI_V13["opensora_v1_3/modeling_inpaint.py"]
    OS_V13 --> REG1["OpenSora_v1_3_models registry"]
    OSI_V13 --> REG2["OpenSoraInpaint_v1_3_models registry"]
    REG1 --> MASTER["Diffusion_models registry"]
    REG2 --> MASTER
```

The model implementations are registered in two global dictionaries:
- `Diffusion_models`: Maps model names to model functions
- `Diffusion_models_class`: Maps model names to model classes

This registration system allows for easy instantiation of different model configurations based on names.

Sources: `opensora/models/diffusion/__init__.py`

## Model Types

### Text-to-Video Model

The text-to-video diffusion model (`OpenSora_v1_3_models`) is the primary generation model that creates videos from text descriptions through the following process:

```mermaid
graph TD
    subgraph "Text-to-Video Generation Pipeline"
        TP["Text Prompt"] --> PR["Prompt Refiner (optional)"]
        PR --> TE["Text Encoder"]
        TE --> EMB["Text Embeddings"]
        RN["Random Noise"] --> DM["OpenSoraDiffusionModel"]
        EMB --> DM
        TS["Timestep Schedule"] --> DM
        DM --> VL["Video Latent"]
        VL --> VD["VAE Decoder"]
        VD --> V["Generated Video"]
    end
```

Sources: `opensora/models/diffusion/__init__.py`, `opensora/sample/sample.py`

### Image-to-Video (Inpainting) Model

The image-to-video model (`OpenSoraInpaint_v1_3_models`) extends the base diffusion model by allowing an initial image to condition the generation process:

```mermaid
graph TD
    subgraph "Image-to-Video Generation Pipeline"
        II["Input Image"] --> IP["Image Preprocessing"]
        IP --> IE["VAE Encoder"]
        IE --> IL["Image Latent"]
        TP["Text Prompt"] --> TE["Text Encoder"]
        TE --> TE_E["Text Embeddings"]
        IL --> MP["MaskProcessor"]
        MP --> M["Masked Image Latent"]
        M --> DM["OpenSoraInpaintDiffusionModel"]
        TE_E --> DM
        TS["Timesteps"] --> DM
        RN["Random Noise"] --> DM
        DM --> VL["Video Latent"]
        VL --> VD["VAE Decoder"]
        VD --> V["Generated Video"]
    end
```

Sources: `opensora/models/diffusion/__init__.py`

## Model Configurations

Open-Sora-Plan includes several diffusion model configurations:

| Model Name | Type | Resolution | Key Features |
|------------|------|------------|--------------|
| opensora-v1.3-base | Text-to-Video | 320x320 | Skiparse attention |
| opensora-v1.3-large | Text-to-Video | 640x640 | Skiparse attention, higher quality |
| opensora-inpaint-v1.3-base | Image-to-Video | 320x320 | Inpainting capability |

Sources: `opensora/models/diffusion/__init__.py`

## Integration with Sampling Pipeline

The diffusion models are integrated into the sampling pipeline as shown below:

```mermaid
graph TD
    subgraph "Sampling Process"
        ARGS["get_args()"] --> INIT["Initialize Environment"]
        INIT --> |"GPU/NPU"| PREP["prepare_pipeline()"]
        PREP --> PIPE["Pipeline with Diffusion Model"]
        ARGS --> |"Optional"| CR["Caption Refiner"]
        PIPE --> RUN["run_model_and_save_samples()"]
        CR --> RUN
        RUN --> |"Optional"| EV["VEnhancer"]
    end
```

Sources: `opensora/sample/sample.py`

### Hardware Support

The diffusion models support both GPU and Huawei NPU hardware:

```mermaid
graph TD
    subgraph "Hardware Support Flow"
        START["sample.py"] --> CHECK["Check Available Hardware"]
        CHECK --> |"GPU Available"| GPU["init_gpu_env()"]
        CHECK --> |"NPU Available"| NPU["init_npu_env()"]
        GPU --> PREP["prepare_pipeline()"]
        NPU --> PREP
        PREP --> PIPE["Pipeline with Diffusion Model"]
        PIPE --> |"On GPU"| GPU_RUN["run_model_and_save_samples()"]
        PIPE --> |"On NPU"| NPU_RUN["run_model_and_save_samples_npu()"]
    end
```

Sources: `opensora/sample/sample.py`

## Post-Processing Options

After generating videos with the diffusion model, optional post-processing steps can enhance quality:

```mermaid
graph TD
    subgraph "Post-Processing Pipeline"
        GV["Generated Video"] --> CHECK["Check args.enhance_video"]
        CHECK --> |"If specified"| FI["Frame Interpolation (VEnhancer)"]
        FI --> EV["Enhanced Video"]
    end
```

The frame interpolation is handled by the `VEnhancer` class which uses a video frame interpolation model to increase the temporal resolution by generating intermediate frames.

Sources: `opensora/sample/sample.py`, `opensora/models/frame_interpolation/interpolation.py`

## Usage in the System

The diffusion models play a central role in the Open-Sora-Plan system:

1. During training, they learn to reverse the diffusion process by predicting the noise added to ground truth video latents.
2. During inference, they start with random noise and iteratively denoise it, guided by text embeddings and/or image latents.

The core generation process is initiated through the sample script, which:
1. Initializes the models on the appropriate device
2. Prepares a pipeline with the diffusion model and VAE
3. Optionally loads the caption refiner
4. Runs the full generation process and saves the output

Sources: `opensora/sample/sample.py`

---

# Page: Prompt Refiner

# Prompt Refiner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Prompt_Refiner.md](docs/Prompt_Refiner.md)
- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/models/prompt_refiner/inference.py](opensora/models/prompt_refiner/inference.py)
- [opensora/models/prompt_refiner/merge.py](opensora/models/prompt_refiner/merge.py)
- [opensora/models/prompt_refiner/train.py](opensora/models/prompt_refiner/train.py)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)

</details>



The Prompt Refiner is a specialized component in the Open-Sora-Plan system that transforms simple user-provided text prompts into more detailed descriptions optimized for video generation. This page documents the purpose, architecture, implementation, and usage of the Prompt Refiner within the text-to-video generation pipeline.

For information about the diffusion models that consume these refined prompts, see [Diffusion Models](#3.2).

## Purpose and Overview

The Prompt Refiner addresses a critical mismatch in text-to-video generation systems: user prompts tend to be brief (fewer than 10 words), while the text annotations used during training are typically dense and detailed. This inconsistency can result in poor visual quality and weak text alignment during inference.

By automatically enhancing simple prompts with additional details about subjects, actions, scenes, camera movements, lighting, and atmosphere, the Prompt Refiner produces descriptions that better align with the training distribution of the diffusion models, yielding higher quality video outputs.

```mermaid
graph TD
    subgraph "User Interaction"
        UP["User Prompt"] --> PR["OpenSoraCaptionRefiner"]
    end
    
    subgraph "T2V Generation Pipeline"
        PR --> RP["Refined Prompt"]
        RP --> TE["Text Encoder"]
        TE --> TE_E["Text Embeddings"]
        TE_E --> DM["Diffusion Model"]
        LA["Latent Representation"] --> DM
        DM --> GEN["Generated Latents"]
        GEN --> VD["VAE Decoder"]
        VD --> VID["Generated Video"]
    end
    
    style PR fill:#fff,stroke:#333,stroke-width:2px
```

Sources: [opensora/utils/sample_utils.py:250-265](), [docs/Report-v1.3.0.md:107-128]()

## Architecture and Implementation

The Prompt Refiner is built on LLaMA 3.1, a large language model fine-tuned for the specific task of prompt refinement using LoRA (Low-Rank Adaptation). This approach allows for efficient adaptation of the large model while maintaining its language understanding capabilities.

### Implementation Details

When processing a prompt, the system:

1. Wraps the user input in a template that instructs the language model to enhance the prompt
2. Processes this templated prompt through the fine-tuned model
3. Returns the refined description for use in video generation

The prompt template used is:

```
Refine the sentence: "{original_prompt}" to contain subject description, action, scene description. 
(Optional: camera language, light and shadow, atmosphere) and conceive some additional actions 
to make the sentence more dynamic. Make sure it is a fluent sentence, not nonsense.
```

The primary implementation is in the `get_refiner_output` method that takes a simple prompt and returns the refined version:

```mermaid
graph TD
    subgraph "LLaMA 3.1 with LoRA"
        UP["User Prompt"] --> TF["Template Formatting"]
        TF --> TM["Templated Message"]
        TM --> TK["Tokenizer"]
        TK --> MD["Model.generate()"]
        MD --> DT["Detokenize"]
        DT --> RP["Refined Prompt"]
    end
    
    subgraph "LoRA Fine-tuning Layers"
        L1["LoRA Adapter: q_proj"]
        L2["LoRA Adapter: k_proj"]
        L3["LoRA Adapter: v_proj"]
        L4["LoRA Adapter: o_proj"]
        L5["LoRA Adapter: gate_proj"]
        L6["LoRA Adapter: up_proj"]
        L7["LoRA Adapter: down_proj"]
    end
    
    MD --- L1
    MD --- L2
    MD --- L3
    MD --- L4
    MD --- L5
    MD --- L6
    MD --- L7
```

Sources: [opensora/models/prompt_refiner/inference.py:6-25](), [opensora/models/prompt_refiner/train.py:52-64]()

## Training Process

The Prompt Refiner is trained on a diverse dataset of approximately 19,500 prompt pairs compiled from multiple sources:

1. **Short captions** (11K from COCO): Representing real user inputs
2. **Tag-based captions** (5K from DiffusionDB): Representing multiple tags combined as prompts
3. **Medium-length captions** (3K from JourneyDB): Generated by large language models
4. **Ultra-long captions** (0.5K): From Sora/Vidu/Pika/Veo and GPT-generated sources

These captions were rewritten using ChatGPT to include more detailed descriptions, following specific instructions to enhance them with subject descriptions, actions, scene details, camera language, lighting, and atmospheric elements.

```mermaid
flowchart TD
    subgraph "Data Sources"
        D1["COCO: 11k short captions"]
        D2["DiffusionDB: 5k tag sets"]
        D3["JourneyDB: 3k medium captions"]
        D4["0.5k ultra-long captions"]
    end
    
    subgraph "Data Processing"
        D1 --> GPT["ChatGPT Rewriting"]
        D2 --> GPT
        D3 --> GPT
        D4 --> GPT
        GPT --> PD["Processed Dataset\n(19.5k pairs)"]
    end
    
    subgraph "LoRA Fine-tuning"
        PD --> FT["LoRA Fine-tuning\nLLaMA 3.1 8B Instruct"]
        HA["Hyperparameters:\nRank=64\nBatch=32\nLR=1.5e-4\nEpochs=1"]
        FT --> PR["Prompt Refiner Model"]
    end
    
    HA --> FT
```

Sources: [docs/Report-v1.3.0.md:107-128](), [opensora/models/prompt_refiner/train.py:1-87]()

### Training Configuration

The model was trained with the following parameters:

| Parameter | Value |
|-----------|-------|
| Base Model | LLaMA 3.1 8B Instruct |
| Fine-tuning Method | LoRA (Low-Rank Adaptation) |
| LoRA Rank | 64 |
| LoRA Alpha | 64 |
| Dropout | 0.1 |
| Batch Size | 32 |
| Learning Rate | 1.5e-4 |
| Warmup Ratio | 0.1 |
| Training Time | ~30 minutes on H100 |
| Epochs | 1 |
| Target Modules | q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj |

Sources: [opensora/models/prompt_refiner/train.py:52-65](), [opensora/models/prompt_refiner/train.py:66-79](), [docs/Report-v1.3.0.md:127-128]()

## Integration with Video Generation Pipeline

The Prompt Refiner is integrated into the video generation pipeline as an optional preprocessing step. When enabled, it intercepts the original prompt, enhances it, and passes the refined version to the text encoder for embedding.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as "OpenSoraPipeline"
    participant Refiner as "OpenSoraCaptionRefiner"
    participant TextEncoder as "Text Encoder"
    participant Diffusion as "Diffusion Model"
    participant VAE as "VAE Decoder"
    
    User->>Pipeline: text_prompt
    
    alt Caption Refiner Enabled
        Pipeline->>Refiner: get_refiner_output(prompt)
        Refiner->>Refiner: Apply template
        Refiner->>Refiner: Process with LLaMA
        Refiner->>Pipeline: refined_prompt
    else Caption Refiner Disabled
        Pipeline->>Pipeline: Use original prompt
    end
    
    Pipeline->>TextEncoder: encode_prompt(prompt)
    TextEncoder->>Pipeline: prompt_embeds
    
    Pipeline->>Diffusion: Forward pass with latents
    Diffusion->>Pipeline: Denoised latents
    
    Pipeline->>VAE: decode_latents(latents)
    VAE->>Pipeline: video
    Pipeline->>User: Generated video
```

Sources: [opensora/utils/sample_utils.py:257-265]()

In the current implementation, the Prompt Refiner is used for text-to-video generation but not for image-to-video inpainting:

```python
# In run_model_and_save_samples function
if args.caption_refiner is not None:
    if args.model_type != 'inpaint' and args.model_type != 'i2v':
        refine_prompt = caption_refiner_model.get_refiner_output(prompt)
        print(f'\nOrigin prompt: {prompt}\n->\nRefine prompt: {refine_prompt}')
        prompt = refine_prompt
    else:
        # Due to the current use of LLM as the caption refiner, additional content 
        # that is not present in the control image will be added.
        # Therefore, caption refiner is not used in this mode.
        print('Caption refiner is not available for inpainting model, use the original prompt...')
```

Sources: [opensora/utils/sample_utils.py:257-265]()

## Example Transformations

The Prompt Refiner significantly expands and enriches user prompts with details that improve video generation quality. Here are some examples:

| Original Prompt | Refined Prompt |
|-----------------|----------------|
| "a dog running" | "A playful golden retriever with a shiny coat sprints joyfully through a sun-dappled meadow, its ears flapping in the breeze and tongue hanging out. The camera follows alongside the dog in a smooth tracking shot as it bounds over small wildflowers, with soft natural lighting creating a warm, cheerful atmosphere." |
| "sunset beach" | "A breathtaking sunset bathes a pristine sandy beach in golden-orange light, with gentle waves rolling onto the shore and creating delicate foam patterns. Silhouettes of palm trees sway slightly in the warm breeze, while the sun descends toward the horizon, casting long shadows and reflecting brilliantly off the water's surface. The camera slowly pans across the scene, capturing the gradient of colors in the sky." |

Sources: [docs/Report-v1.3.0.md:107-128]()

## Training and Using Your Own Prompt Refiner

The repository includes scripts for training, merging, and using a custom Prompt Refiner. The training data and pre-trained models are available on HuggingFace.

### Training Steps

1. Prepare the dataset in JSON format with instruction, input, and output fields
2. Run the training script with the base LLaMA model
3. Merge the LoRA weights with the base model
4. Use the merged model for inference

```bash
# Training
python opensora/models/prompt_refiner/train.py \
    --data_path path/to/data.json \
    --model_path path/to/llama_model \ 
    --lora_out_path path/to/save/lora_model

# Merging
python opensora/models/prompt_refiner/merge.py \
    --base_path path/to/llama_model \
    --lora_in_path path/to/save/lora_model \
    --lora_out_path path/to/save/merge_model

# Inference
python opensora/models/prompt_refiner/inference.py \
    --mode_path path/to/merged_model \
    --prompt "a dog running"
```

Sources: [docs/Prompt_Refiner.md:1-56](), [opensora/models/prompt_refiner/train.py:26-42](), [opensora/models/prompt_refiner/merge.py:8-17](), [opensora/models/prompt_refiner/inference.py:6-25]()

---

# Page: Data Pipeline

# Data Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/dataset/__init__.py](opensora/dataset/__init__.py)
- [opensora/dataset/t2v_datasets.py](opensora/dataset/t2v_datasets.py)
- [opensora/utils/dataset_utils.py](opensora/utils/dataset_utils.py)

</details>



The Data Pipeline in Open-Sora-Plan is responsible for loading, processing, and batching data for training and inference. It handles both video and image inputs paired with text captions, supporting text-to-video and image-to-video generation tasks. This page documents the architecture and components of the data pipeline, explaining how data flows from raw inputs to model-ready batches.

For information about specific dataset management details, see [Dataset Management](#4.1).

## Architecture Overview

The data pipeline is designed to efficiently handle diverse inputs while ensuring consistent outputs for the model training process. It provides mechanisms for dynamic resolution handling, temporal sampling, and batch creation with similar-sized items to minimize padding.

```mermaid
flowchart TD
    subgraph "Raw Data"
        Videos[".mp4 Videos"]
        Images[".jpg Images"]
        Captions["Text Captions"]
    end

    subgraph "Dataset Classes"
        T2V["T2V_dataset"]
        I2V["Inpaint_dataset"]
    end

    subgraph "Data Processing"
        VL["Video Loading\ndecord_read/opencv_read"]
        IL["Image Loading"]
        TP["Text Processing\ntokenization"]
        TF["Transformations\nToTensorVideo/MaxHWResizeVideo"]
        TS["Temporal Sampling\nTemporalRandomCrop"]
    end
    
    subgraph "Batching"
        LGS["LengthGroupedSampler"]
        CL["Collate"]
        PAD["Padding"]
    end
    
    Videos --> T2V
    Images --> T2V
    Images --> I2V
    Captions --> T2V
    Captions --> I2V
    
    T2V --> VL
    T2V --> IL
    T2V --> TP
    I2V --> IL
    I2V --> TP
    
    VL --> TS
    VL --> TF
    IL --> TF
    
    TS --> TF
    TF --> LGS
    
    LGS --> CL
    CL --> PAD
    
    PAD --> Out["Model-Ready Batches\npixel_values, attention_mask, tokens"]
```

Sources: [opensora/dataset/__init__.py:1-54](), [opensora/dataset/t2v_datasets.py:172-657]()

## Dataset Classes

The data pipeline is built around two primary dataset classes that implement PyTorch's Dataset interface:

1. **T2V_dataset**: For text-to-video generation, handling both video and image inputs
2. **Inpaint_dataset**: For image-to-video generation with inpainting capabilities

Both classes share similar preprocessing steps but differ in how they handle inputs and masking.

```mermaid
classDiagram
    class Dataset {
        <<PyTorch>>
        +__len__()
        +__getitem__(idx)
    }
    
    class T2V_dataset {
        +__init__(args, transform, temporal_sample, tokenizer_1, tokenizer_2)
        +__len__()
        +__getitem__(idx)
        +get_data(idx)
        +get_video(idx)
        +get_image(idx)
        +define_frame_index(data)
        +decord_read(video_data)
        +opencv_read(video_data)
        +get_actual_frame(...)
    }
    
    class Inpaint_dataset {
        +__init__(args, resize_transform, transform, temporal_sample, tokenizer_1, tokenizer_2)
        +__len__()
        +__getitem__(idx)
        +process_data(...)
    }
    
    class DataSetProg {
        <<Singleton>>
        +set_cap_list(num_workers, cap_list, n_elements)
        +get_item(work_info)
    }
    
    Dataset <|-- T2V_dataset
    Dataset <|-- Inpaint_dataset
    T2V_dataset --> DataSetProg : uses
```

Sources: [opensora/dataset/t2v_datasets.py:75-111](), [opensora/dataset/t2v_datasets.py:172-173](), [opensora/dataset/__init__.py:34-54]()

## Data Flow Pipeline

The data pipeline follows a sequence of operations from data loading to batch creation:

```mermaid
flowchart LR
    subgraph "Configuration"
        args["Arguments\nnum_frames, train_fps, max_height, etc"]
    end
    
    subgraph "Dataset Initialization"
        load["Load Dataset Annotations"]
        filter["Filter by Resolution, Duration, etc.\ndefine_frame_index()"]
        index["Create Frame Indices"]
    end
    
    subgraph "Sample Loading" 
        fetch["Fetch Sample by Index\n__getitem__"]
        vid_load["Load Video\ndecord_read/opencv_read"]
        img_load["Load Image"]
        txt_load["Load Text Captions"]
    end
    
    subgraph "Processing"
        temp_sample["Temporal Sampling\nTemporalRandomCrop"]
        transform["Apply Transformations\nToTensorVideo/MaxHWResizeVideo"]
        normalize["Normalize"]
        tokenize["Tokenize Text"]
    end
    
    subgraph "Batch Creation"
        sample["Sample with LengthGroupedSampler"]
        collate["Collate Batch\ngroup items of similar shape"]
        pad["Pad to Consistent Dimensions"]
    end
    
    args --> load
    load --> filter
    filter --> index
    
    index --> fetch
    fetch --> vid_load
    fetch --> img_load
    fetch --> txt_load
    
    vid_load --> temp_sample
    temp_sample --> transform
    img_load --> transform
    transform --> normalize
    txt_load --> tokenize
    
    normalize --> sample
    tokenize --> sample
    sample --> collate
    collate --> pad
    
    pad --> output["Model Input Batch\npixel_values, attention_mask, tokens"]
```

Sources: [opensora/dataset/t2v_datasets.py:226-238](), [opensora/utils/dataset_utils.py:53-178]()

## Data Loading and Filtering

The data pipeline begins by loading dataset annotations and applying filtering criteria to ensure data quality.

### Annotation Format

The dataset expects annotations in JSON or Pickle format, with each entry containing:
- `path`: Path to the video or image file
- `cap`: Caption text (single string or list of alternatives)
- `resolution`: Object containing height and width
- `num_frames` & `fps`: For video files
- Optional `aesthetic` or `aes`: Aesthetic score for quality filtering

### Filtering Process

The filtering process includes several steps to ensure high-quality training data:

```mermaid
flowchart TD
    load["Load Annotations"] --> check_cap["Check for Caption"]
    check_cap -- "No caption" --> discard1["Discard"]
    check_cap -- "Has caption" --> check_res["Check Resolution"]
    
    check_res -- "Missing/invalid resolution" --> discard2["Discard"]
    check_res -- "Valid resolution" --> resize["Calculate Target Size\nmaxhwresize()"]
    
    resize --> check_size["Check Size Constraints"]
    check_size -- "Too small (< min_hxw)" --> discard3["Discard"]
    check_size -- "Acceptable size" --> check_aspect["Check Aspect Ratio"]
    
    check_aspect -- "Outside ratio limits" --> discard4["Discard"]
    check_aspect -- "Within ratio limits" --> vid_check{{"Is Video?"}}
    
    vid_check -- "Yes" --> check_duration["Check Duration"]
    check_duration -- "Too long" --> discard5["Discard"]
    check_duration -- "Too short" --> discard6["Discard"]
    check_duration -- "Appropriate length" --> sample_frames["Calculate Frame Indices"]
    
    vid_check -- "No" --> add_img["Add to Dataset\nwith single frame index"]
    
    sample_frames --> add_vid["Add to Dataset\nwith frame indices"]
    
    add_img --> filter_shape["Filter by Shape Frequency\n(require minimum batch count)"]
    add_vid --> filter_shape
    
    filter_shape --> final["Final Dataset"]
```

Sources: [opensora/dataset/t2v_datasets.py:360-566]()

## Video Processing Flow

Videos require specific processing to handle temporal dimensions:

### Frame Selection Process

```mermaid
flowchart TD
    init["Video File\n.mp4"] --> decord["Initialize Decoder\nDecordDecoder"]
    decord --> resample["Resample Frames Based on FPS\nvideo_fps → train_fps"]
    resample --> speedup["Apply Speed Factor\nOptionally accelerate sequence"]
    speedup --> temporal["Apply Temporal Sampling\nrandom crop if too long"]
    temporal --> adjust_length["Adjust to Divisible Length\nfor VAE encoding"]
    adjust_length --> read["Read Selected Frames"]
    read --> transform["Apply Spatial Transforms\nresize, crop, normalize"]
    transform --> tensor["To Tensor Format\nC T H W"]
```

Sources: [opensora/dataset/t2v_datasets.py:568-657]()

## Batching Strategy

The data pipeline uses a sophisticated batching strategy to minimize padding and optimize training efficiency:

### Length-Grouped Sampling

```mermaid
flowchart TD
    dataset["Dataset Items"] --> group["Group by Shape\n'{frames}x{height}x{width}'"]
    group --> sort["Sort Groups by Frequency"]
    sort --> shuffle_within["Shuffle Within Groups"]
    shuffle_within --> megabatch["Create Megabatches\nworld_size × batch_size"]
    megabatch --> split["Split for Distributed Training"]
    split --> shuffle_global["Shuffle Megabatches Globally"]
    shuffle_global --> dataloader["DataLoader\nwith Collate function"]
```

Sources: [opensora/utils/dataset_utils.py:260-365]()

## Collation and Padding

When forming batches, the pipeline handles variable-sized inputs by padding:

```mermaid
flowchart LR
    inputs["Batch Inputs\nVariable sizes"] --> check_shape["Check Input Shapes"]
    check_shape --> group_filter["Filter to Most Common Shape\nif group_data=True"]
    group_filter --> calc_max["Calculate Maximum Dimensions\npad_max_t, pad_max_h, pad_max_w"]
    calc_max --> pad["Pad Each Sample\nto uniform size"]
    pad --> create_mask["Create Attention Mask\nfor valid regions"]
    create_mask --> stack["Stack Tensors\ninto Batch"]
```

Sources: [opensora/utils/dataset_utils.py:86-178]()

## Transforms Pipeline

The transformations applied to video and image data include:

| Transform | Purpose | Applied To |
|-----------|---------|------------|
| `ToTensorVideo` | Convert numpy array to tensor | Videos & Images |
| `MaxHWResizeVideo` | Resize to max resolution while maintaining aspect ratio | Videos & Images |
| `SpatialStrideCropVideo` | Crop to dimensions divisible by stride | Videos & Images |
| `CenterCropResizeVideo` | Fixed resolution crop and resize | Videos & Images (when force_resolution=True) |
| `TemporalRandomCrop` | Select random temporal segment | Videos only |
| `NormalizeVideo` | Normalize pixel values | Videos & Images |

Sources: [opensora/dataset/__init__.py:19-43]()

## Integration with Training

The data pipeline integrates with the training system through the DataLoader, which uses the collation function to create batches:

```mermaid
flowchart TD
    args["Training Arguments"] --> get_dataset["getdataset()\nselect dataset class"]
    get_dataset --> create_sampler["Create LengthGroupedSampler"]
    create_sampler --> create_loader["Create DataLoader\nwith Collate function"]
    create_loader --> training["Training Loop"]
    
    subgraph "Batch Structure"
        pixel_values["pixel_values\n[B, C, T, H, W]"]
        attention_mask["attention_mask\n[B, T, H, W]"]
        input_ids["input_ids_1/2\n[B, L]"]
        cond_mask["cond_mask_1/2\n[B, L]"]
    end
    
    training --> pixel_values
    training --> attention_mask
    training --> input_ids
    training --> cond_mask
```

Sources: [opensora/dataset/__init__.py:19-54](), [opensora/utils/dataset_utils.py:53-178]()

## Key Configuration Parameters

The data pipeline behavior is controlled by several important parameters:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `num_frames` | Target number of frames for videos | 93 |
| `train_fps` | Target frames per second | 18 |
| `max_height`/`max_width` | Maximum dimensions for images/videos | 640 |
| `hw_stride` | Spatial dimension stride for divisibility | 16 |
| `ae_stride_t` | Temporal stride for VAE | 4 |
| `force_resolution` | Whether to force exact resolution | False |
| `max_hxw` | Maximum pixel count (height × width) | 384×384 |
| `min_hxw` | Minimum pixel count | 384×288 |
| `drop_short_ratio` | Probability to drop videos shorter than num_frames | 0.0 |
| `speed_factor` | Factor to accelerate videos | 1.0 |
| `cfg` | Classifier-free guidance probability | 0.1 |
| `group_data` | Whether to group data by shape for batching | True |

Sources: [opensora/dataset/__init__.py:68-104](), [opensora/dataset/t2v_datasets.py:173-190]()

## Performance Optimizations

The data pipeline includes several optimizations for performance:

1. **Singleton Data Catalog**: Uses a singleton pattern (`DataSetProg`) to manage dataset access across workers
2. **Thread Pool**: Employs a ThreadPoolExecutor with timeouts to handle hanging data loading operations
3. **Error Recovery**: Automatically selects alternative samples when errors occur
4. **Length-Grouped Batching**: Minimizes padding by grouping similarly-sized samples
5. **Pre-filtering**: Removes samples that would create inefficient batches
6. **Caching**: Configuration to support optimized video frame access

Sources: [opensora/dataset/t2v_datasets.py:62-111](), [opensora/dataset/t2v_datasets.py:216-237]()

---

# Page: Dataset Management

# Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/dataset/__init__.py](opensora/dataset/__init__.py)
- [opensora/dataset/t2v_datasets.py](opensora/dataset/t2v_datasets.py)
- [opensora/utils/dataset_utils.py](opensora/utils/dataset_utils.py)

</details>



## Purpose and Scope

This document details the dataset management system for Open-Sora-Plan, which is responsible for loading, filtering, preparing, and batching training data for both text-to-video and image-to-video generation models. The system handles diverse data sources including videos and images with associated captions, and incorporates specialized processing for optimal training efficiency.

For information about data preprocessing techniques applied to the loaded data, see [Data Preprocessing](#4.2).

Sources: [opensora/dataset/__init__.py:19-54](), [opensora/dataset/t2v_datasets.py:172-192]()

## Dataset Types and Initialization

Open-Sora-Plan supports two primary dataset types, each with specific initialization parameters and processing pipelines:

1. **Text-to-Video (T2V)**: Handles video data paired with text captions
2. **Image-to-Video (I2V/Inpaint)**: Handles image data paired with text captions for inpainting tasks

The dataset initialization is managed through a factory function `getdataset()` that configures the appropriate dataset class based on the task.

```mermaid
flowchart TB
    subgraph "Dataset Initialization"
        args["Configuration Args"]
        dataset_factory["getdataset()"]
        
        subgraph "Dataset Classes"
            t2v["T2V_dataset"]
            i2v["Inpaint_dataset"]
        end
        
        subgraph "Text Processing"
            tok1["tokenizer_1 (Primary)"]
            tok2["tokenizer_2 (Optional)"]
        end
        
        subgraph "Transforms"
            temp["TemporalRandomCrop"]
            resize["Resize Transformations"]
            tensor["ToTensorVideo"]
            norm["Normalization"]
        end
    end
    
    args --> dataset_factory
    dataset_factory -- "dataset='t2v'" --> t2v
    dataset_factory -- "dataset='i2v' or 'inpaint'" --> i2v
    
    dataset_factory --> tok1
    dataset_factory -- "if text_encoder_name_2" --> tok2
    
    dataset_factory --> temp
    dataset_factory --> resize
    dataset_factory --> tensor
    dataset_factory --> norm
    
    t2v --> configured_dataset["Configured Dataset"]
    i2v --> configured_dataset
    tok1 --> configured_dataset
    tok2 --> configured_dataset
    temp --> configured_dataset
    resize --> configured_dataset
    tensor --> configured_dataset
    norm --> configured_dataset
```

Sources: [opensora/dataset/__init__.py:19-54]()

## Data Configuration

The dataset system is highly configurable through a comprehensive set of parameters:

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `data` | Path to data specification file | "train_data/train.txt" |
| `num_frames` | Target number of frames for video processing | 93 |
| `train_fps` | Target frames per second for training | 24 |
| `max_height` / `max_width` | Maximum dimensions for images/videos | 640, 640 |
| `hw_stride` | Spatial stride for cropping | 16 |
| `ae_stride_t` | Temporal stride for autoencoder | 4 |
| `max_hxw` | Maximum total pixels (height × width) | 384*384 |
| `min_hxw` | Minimum total pixels (height × width) | 384*288 |
| `model_max_length` | Maximum token length for text | 512 |
| `force_resolution` | Whether to enforce specific resolution | False |
| `group_data` | Whether to group similar data dimensions | True |
| `drop_short_ratio` | Ratio for dropping short videos | 0.0 |
| `speed_factor` | Speed factor for temporal sampling | 1.0 |

Sources: [opensora/dataset/t2v_datasets.py:172-192](), [opensora/dataset/__init__.py:68-105]()

## Data Source Management

### Data Source Organization

The system accepts a text file containing comma-separated entries, where each entry specifies:
1. A root directory 
2. A JSON/pickle annotation file

The annotation files contain detailed metadata about each video or image, including:
- File path (relative to the root directory)
- Caption(s)
- Resolution information
- Frame count and fps (for videos)
- Optional aesthetic score
- Optional temporal cut points

```mermaid
flowchart TD
    subgraph "Data Source Structure"
        txt_file["Data Specification File (.txt)"]
        
        subgraph "Entry Format"
            dir["Root Directory"]
            anno["Annotation File (.json/.pkl)"]
        end
        
        subgraph "Annotation Contents"
            meta_img["Image Metadata Items"]
            meta_vid["Video Metadata Items"]
        end
        
        subgraph "Image Metadata"
            img_path["path"]
            img_cap["cap (text captions)"]
            img_res["resolution (height, width)"]
            img_aes["aesthetic (optional score)"]
        end
        
        subgraph "Video Metadata"
            vid_path["path"]
            vid_cap["cap (text captions)"]
            vid_res["resolution (height, width)"]
            vid_frames["num_frames"]
            vid_fps["fps"]
            vid_cut["cut (start frame indices)"]
            vid_aes["aesthetic (optional score)"]
        end
    end
    
    txt_file --> dir
    txt_file --> anno
    anno --> meta_img
    anno --> meta_vid
    
    meta_img --> img_path
    meta_img --> img_cap
    meta_img --> img_res
    meta_img --> img_aes
    
    meta_vid --> vid_path
    meta_vid --> vid_cap
    meta_vid --> vid_res
    meta_vid --> vid_frames
    meta_vid --> vid_fps
    meta_vid --> vid_cut
    meta_vid --> vid_aes
```

Sources: [opensora/dataset/t2v_datasets.py:360-566]()

### Data Filtering and Selection

The system implements comprehensive filtering to select appropriate samples:

1. **Resolution Filtering**:
   - Ensures height and width are valid
   - Enforces minimum and maximum total pixel count
   - Maintains aspect ratio within acceptable bounds

2. **Video-Specific Filtering**:
   - Removes videos that are too short or too long
   - Ensures frame count is compatible with model architecture
   - Handles high-fps videos by resampling to target fps

3. **Shape-Based Grouping**:
   - Groups data by similar dimensions for efficient batching
   - Filters out uncommon shapes to improve training stability

The filtering process generates detailed statistics for monitoring data quality and utilization.

Sources: [opensora/dataset/t2v_datasets.py:360-566]()

## Data Loading Pipeline

The data loading pipeline is responsible for fetching and preparing data samples efficiently:

```mermaid
flowchart TB
    subgraph "Data Loading Pipeline"
        get_item["__getitem__(idx)"]
        get_data["get_data(idx)"]
        
        subgraph "Video Processing"
            get_video["get_video(idx)"]
            decord_read["decord_read(video_data)"]
            opencv_read["opencv_read(video_data)"]
            get_frame["get_actual_frame(...)"]
        end
        
        subgraph "Image Processing"
            get_image["get_image(idx)"]
        end
        
        subgraph "Text Processing"
            text_process["text_preprocessing(...)"]
            tokenize["tokenizer(text, ...)"]
        end
    end
    
    get_item --> get_data
    get_data -- "path ends with .mp4" --> get_video
    get_data -- "else" --> get_image
    
    get_video -- "video_reader='decord'" --> decord_read
    get_video -- "video_reader='opencv'" --> opencv_read
    decord_read --> get_frame
    opencv_read --> get_frame
    
    get_video --> text_process
    get_image --> text_process
    text_process --> tokenize
    
    get_video -- "return dict(...)" --> result[("Final Sample Dict")]
    get_image -- "return dict(...)" --> result
```

Key features of the loading pipeline:

1. **Thread-based Safety**: Uses a thread executor with timeout for error resilience
2. **Video Decoder Options**: Supports both Decord and OpenCV backends
3. **Frame Selection**: Intelligent frame selection based on fps and target frames
4. **Error Handling**: Graceful recovery from corrupted or problematic files

Sources: [opensora/dataset/t2v_datasets.py:226-358](), [opensora/dataset/t2v_datasets.py:568-657]()

## Batch Sampling and Collation

The system uses specialized sampling and collation strategies to handle variable-sized data efficiently:

### Length-Grouped Sampling

The `LengthGroupedSampler` creates batches of similar dimensions to minimize padding and maximize GPU utilization:

1. **Shape-Based Grouping**: Groups samples by their dimensions (frames × height × width)
2. **Balanced Batch Creation**: Distributes samples across workers for distributed training
3. **Randomized Order**: Maintains randomness between epochs while preserving grouping

```mermaid
flowchart TB
    subgraph "Length-Grouped Sampling"
        lengths["Sample Dimensions"]
        counter["Count Dimensions"]
        grouped_indices["Group by Dimensions"]
        
        subgraph "Batch Construction"
            megabatches["Create Megabatches"]
            split_chunks["Split to Even Chunks"]
            shuffle["Shuffle Megabatches"]
        end
        
        worker_batches["Worker-Specific Batches"]
    end
    
    lengths --> counter
    counter --> grouped_indices
    grouped_indices --> megabatches
    megabatches --> split_chunks
    split_chunks --> shuffle
    shuffle --> worker_batches
```

Sources: [opensora/utils/dataset_utils.py:181-325](), [opensora/utils/dataset_utils.py:327-365]()

### Batch Collation

The `Collate` class handles the complex task of combining samples into batches:

1. **Dynamic Padding**: Pads samples to match the largest dimension in the batch
2. **Attention Mask Generation**: Creates masks for variable-length sequences
3. **Shape Alignment**: Ensures all dimensions are multiples of model stride requirements

Key padding calculations ensure that dimensions are compatible with the model's downsampling and upsampling operations:

```
pad_max_t = pad_to_multiple(max_t-1+ae_stride_t, t_ds_stride) + 1 - ae_stride_t
pad_max_h = pad_to_multiple(max_h, ds_stride)
pad_max_w = pad_to_multiple(max_w, ds_stride)
```

These calculations ensure that after encoding and decoding, the model produces correctly aligned outputs.

Sources: [opensora/utils/dataset_utils.py:53-178]()

## Special Handling Features

The dataset system includes several specialized features:

1. **Dynamic Speed Control**: Adjusts temporal sampling to simulate different video speeds
2. **Temporal Alignment**: Ensures frame counts are compatible with model architecture
3. **Chinese Text Support**: Detection and handling of Chinese text in captions
4. **Aesthetic Score Integration**: Appends aesthetic score information to prompts
5. **Classifier-Free Guidance**: Supports training with empty text conditions at specified ratio

Sources: [opensora/dataset/t2v_datasets.py:226-305](), [opensora/dataset/t2v_datasets.py:625-657]()

## Dataset Progression Singleton

The system implements a singleton pattern to track dataset progression across workers:

```mermaid
classDiagram
    class SingletonMeta {
        +__call__(*args, **kwargs)
        -_instances
    }
    
    class DataSetProg {
        +cap_list
        +elements
        +num_workers
        +n_elements
        +worker_elements
        +n_used_elements
        +set_cap_list(num_workers, cap_list, n_elements)
        +get_item(work_info)
    }
    
    SingletonMeta <|-- DataSetProg
    
    class T2V_dataset {
        +__init__(args, transform, temporal_sample, tokenizer_1, tokenizer_2)
        +__getitem__(idx)
        +get_data(idx)
        +get_video(idx)
        +get_image(idx)
        +define_frame_index(data)
    }
    
    DataSetProg <-- T2V_dataset : "uses"
```

The `DataSetProg` singleton:
1. Maintains dataset state across workers
2. Tracks which elements have been processed
3. Ensures each worker processes distinct portions of the dataset
4. Provides a centralized access point for dataset elements

Sources: [opensora/dataset/t2v_datasets.py:62-111]()

## Summary

The dataset management system in Open-Sora-Plan provides a robust foundation for handling diverse video and image data for generative model training. Its key strengths include:

1. Flexible support for both text-to-video and image-to-video tasks
2. Comprehensive filtering and validation of data samples
3. Efficient batch construction for optimized training
4. Specialized handling of temporal and spatial dimensions
5. Error resilience through timeout mechanisms and fallback strategies

This system enables the efficient training of large-scale video generation models on heterogeneous data sources while maintaining consistent batch dimensions and optimizing GPU utilization.

---

# Page: Data Preprocessing

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/dataset/t2v_datasets.py](opensora/dataset/t2v_datasets.py)
- [opensora/dataset/transform.py](opensora/dataset/transform.py)
- [opensora/models/text_encoder/__init__.py](opensora/models/text_encoder/__init__.py)
- [opensora/utils/dataset_utils.py](opensora/utils/dataset_utils.py)
- [pyproject.toml](pyproject.toml)

</details>



## Overview

This document details the data preprocessing pipeline for the Open-Sora-Plan system. Data preprocessing is a critical component that transforms raw video and image data, along with their associated text descriptions, into a format suitable for training the diffusion models. The preprocessing pipeline handles filtering, transformation, normalization, and batching of multimodal data.

For information about dataset management after preprocessing, see [Dataset Management](#4.1).

Sources: [opensora/dataset/t2v_datasets.py:1-5]()

## Architecture

The data preprocessing system consists of several interconnected components that handle different aspects of preparing data for model training.

```mermaid
flowchart TD
    subgraph "Data Sources"
        raw_video["Raw Video Files (.mp4)"]
        raw_image["Raw Image Files (.jpg)"]
        raw_text["Text Captions"]
        metadata["Metadata (resolution, fps, etc.)"]
    end

    subgraph "Data Filtering"
        resolution_filter["Resolution Filtering"]
        aspect_filter["Aspect Ratio Filtering"]
        duration_filter["Duration Filtering"]
        quality_filter["Quality Filtering"]
    end

    subgraph "Video Processing"
        video_reader["Video Reader (Decord/OpenCV)"]
        frame_sampler["Frame Sampling"]
        temporal_crop["Temporal Cropping"]
        speed_adjustment["Speed Adjustment"]
    end

    subgraph "Image Processing"
        image_reader["Image Reader (PIL)"]
    end

    subgraph "Spatial Transforms"
        resize["Resize"]
        crop["Crop"]
        normalize["Normalize"]
        to_tensor["ToTensor"]
    end

    subgraph "Text Processing"
        text_clean["Text Cleaning"]
        text_augment["Text Augmentation"]
        tokenize["Tokenization"]
    end

    subgraph "Batch Preparation"
        collate["Collation"]
        length_sampler["Length-Grouped Sampling"]
        padding["Padding"]
    end

    raw_video --> resolution_filter
    raw_image --> resolution_filter
    raw_text --> text_clean
    metadata --> resolution_filter
    metadata --> aspect_filter
    metadata --> duration_filter
    metadata --> quality_filter

    resolution_filter --> video_reader
    resolution_filter --> image_reader
    aspect_filter --> video_reader
    aspect_filter --> image_reader
    duration_filter --> video_reader
    quality_filter --> text_augment

    video_reader --> frame_sampler
    frame_sampler --> temporal_crop
    temporal_crop --> speed_adjustment
    speed_adjustment --> resize
    image_reader --> resize

    resize --> crop
    crop --> normalize
    normalize --> to_tensor

    text_clean --> text_augment
    text_augment --> tokenize

    to_tensor --> collate
    tokenize --> collate
    collate --> length_sampler
    length_sampler --> padding
```

Sources: [opensora/dataset/t2v_datasets.py:172-300](), [opensora/utils/dataset_utils.py:327-365]()

## Data Filtering and Selection

Before processing, the system applies several filtering criteria to ensure data quality and compatibility with the model architecture.

### Resolution and Aspect Ratio Filtering

Videos and images are filtered based on their resolution and aspect ratio:

```mermaid
flowchart TD
    input["Input: h, w"] --> check_maxhxw{"h×w > max_hxw?"}
    check_maxhxw -- "Yes" --> scale["Scale down to fit max_hxw"]
    check_maxhxw -- "No" --> keep["Keep original size"]
    scale --> check_minhxw{"h×w < min_hxw?"}
    keep --> check_minhxw
    check_minhxw -- "Yes" --> discard["Discard data"]
    check_minhxw -- "No" --> check_aspect{"min_ratio ≤ h/w ≤ max_ratio?"}
    check_aspect -- "No" --> discard
    check_aspect -- "Yes" --> adjust["Adjust to stride multiple"]
    adjust --> output["Output: sample_h, sample_w"]
```

The system filters video and image data based on:
- Maximum and minimum resolution (h×w)
- Aspect ratio constraints
- Compatibility with model strides

Key functions:
- `filter_resolution()`: Checks if height/width ratio is within acceptable bounds
- `maxhwresize()`: Scales down dimensions to fit within maximum resolution
- `get_params()`: Adjusts dimensions to be multiples of the stride

Sources: [opensora/dataset/t2v_datasets.py:128-132](), [opensora/dataset/t2v_datasets.py:446-471](), [opensora/dataset/transform.py:300-308]()

### Video Duration Filtering

For videos, the system also applies filters based on duration:

- Too long videos (exceeding `too_long_factor * num_frames * fps / train_fps * speed_factor`) are filtered out
- Very short videos can be filtered based on the `drop_short_ratio` parameter
- Videos must have a duration that's compatible with the model's temporal stride

The frame selection process ensures that each video has a valid number of frames that can be properly encoded by the VAE model, respecting the temporal stride requirements.

Sources: [opensora/dataset/t2v_datasets.py:113-126](), [opensora/dataset/t2v_datasets.py:480-508]()

## Video Processing Pipeline

### Video Loading and Decoding

The system supports two video decoding backends:

1. **Decord**: A high-performance video decoding library
2. **OpenCV**: A fallback option for compatibility

The `DecordDecoder` class provides methods for extracting video metadata (FPS, frame count, dimensions) and retrieving batches of frames.

Sources: [opensora/dataset/t2v_datasets.py:140-170](), [opensora/utils/dataset_utils.py:21-43]()

### Frame Sampling and Temporal Processing

Frame sampling is handled through multiple steps:

1. **FPS Adjustment**: Videos with different frame rates are resampled to match the target FPS
   ```python
   frame_interval = 1.0 if abs(fps - self.train_fps) < 0.1 else fps / self.train_fps
   ```

2. **Speed Factor**: Videos can be sped up by skipping frames according to the `speed_factor` parameter
   ```python
   speed_factor = min(self.speed_factor, max_speed_factor)
   target_frame_count = int(len(frame_indices) / speed_factor)
   ```

3. **Temporal Cropping**: For videos longer than the target duration, the system samples a continuous segment
   ```python
   begin_index, end_index = self.temporal_sample(len(frame_indices))
   ```

4. **VAE Compatibility**: The final frame count is adjusted to ensure compatibility with the VAE model's temporal stride
   ```python
   end_frame_idx = find_closest_y(len(frame_indices), vae_stride_t=self.ae_stride_t, model_ds_t=self.sp_size)
   ```

Sources: [opensora/dataset/t2v_datasets.py:625-657](), [opensora/dataset/transform.py:602-636]()

## Spatial Transformations

Both videos and images undergo spatial transformations to ensure consistent dimensions and model compatibility:

### Resize Operations

The system provides several resize operations:

1. `MaxHWResizeVideo`: Resizes images/videos to fit within a maximum h×w constraint while preserving aspect ratio
2. `LongSideResizeVideo`: Resizes based on the longer side while preserving aspect ratio
3. `CenterCropResizeVideo`: Center crops and then resizes to the target dimensions

The resize operations respect hardware-efficient dimensions, adjusting to multiples of the model's spatial stride.

Sources: [opensora/dataset/transform.py:265-280](), [opensora/dataset/transform.py:345-372]()

### Cropping Operations

Various cropping strategies are implemented:

1. `RandomCropVideo`: Random spatial cropping
2. `CenterCropVideo`: Center cropping
3. `SpatialStrideCropVideo`: Ensures dimensions are multiples of the model stride

The cropping operations are critical for ensuring uniform dimensions within each batch.

Sources: [opensora/dataset/transform.py:219-283](), [opensora/dataset/transform.py:474-501]()

## Text Processing

### Text Cleaning and Augmentation

The preprocessing pipeline includes several text processing steps:

1. **Basic Cleaning**: Fixes common text issues using `ftfy`, unescapes HTML entities, and normalizes whitespace
   ```python
   text = ftfy.fix_text(text)
   text = html.unescape(html.unescape(text))
   text = re.sub(r"\s+", " ", text)
   ```

2. **Caption Augmentation**: Adds information about image/video attributes
   - Aesthetic notices: "This image has a high aesthetic quality"
   - Masking notices: "The faces in this image are blurred"
   - Watermark notices: "This video has a faint Shutterstock watermark in the center"

3. **Conditional Dropout**: Text captions can be randomly dropped based on the `cfg` parameter to enable classifier-free guidance

Sources: [opensora/dataset/transform.py:683-823](), [opensora/dataset/t2v_datasets.py:271-276]()

### Tokenization

Text is tokenized using one or two encoders:

1. Primary tokenizer (required): Based on models like T5 or CLIP
2. Secondary tokenizer (optional): Provides additional text embeddings

The tokenization process:
- Handles maximum sequence length restrictions
- Adds special tokens
- Generates attention masks
- Supports multiple languages when using multilingual models like mT5

```python
text_tokens_and_mask_1 = self.tokenizer_1(
    text,
    max_length=self.model_max_length,
    padding='max_length',
    truncation=True,
    return_attention_mask=True,
    add_special_tokens=True,
    return_tensors='pt'
)
```

Sources: [opensora/dataset/t2v_datasets.py:275-300](), [opensora/models/text_encoder/__init__.py:1-24]()

## Batch Preparation

### Collation

The `Collate` class handles the conversion of individual samples into training batches:

1. Gathers pixel values, input IDs, and attention masks from individual samples
2. Pads video/image tensors to uniform dimensions
3. Creates attention masks for the latent representations
4. Stacks tensors into batches

A key function is `pad_to_multiple()`, which ensures dimensions are multiples of the model's strides:
```python
pad_max_t, pad_max_h, pad_max_w = pad_to_multiple(max_t-1+self.ae_stride_t, t_ds_stride), \
                                 pad_to_multiple(max_h, ds_stride), \
                                 pad_to_multiple(max_w, ds_stride)
```

Sources: [opensora/utils/dataset_utils.py:53-178]()

### Length-Grouped Sampling

The `LengthGroupedSampler` improves training efficiency by grouping samples of similar dimensions:

1. Groups samples based on their dimensions (temporal and spatial)
2. Creates batches from similar-sized samples
3. Shuffles batches to maintain randomness while preserving efficiency
4. Supports distributed training with proper data sharding

This approach minimizes padding and maximizes GPU utilization.

Sources: [opensora/utils/dataset_utils.py:327-365](), [opensora/utils/dataset_utils.py:260-324]()

## Configuration Options

The data preprocessing pipeline is highly configurable through numerous parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_frames` | Target number of frames for video clips | Varies |
| `train_fps` | Target frame rate for training | 24 |
| `speed_factor` | Factor for speeding up videos | 1.0 |
| `max_height`/`max_width` | Maximum spatial dimensions | Depends on model |
| `drop_short_ratio` | Probability of dropping short videos | Varies |
| `hw_stride` | Spatial stride for dimension adjustment | Model-dependent |
| `ae_stride_t` | Temporal stride for the VAE | Model-dependent |
| `force_resolution` | Whether to force specific dimensions | False |
| `max_hxw` | Maximum resolution (height × width) | Model-dependent |
| `min_hxw` | Minimum resolution (height × width) | Model-dependent |
| `model_max_length` | Maximum token length for text | Tokenizer-dependent |
| `cfg` | Classifier-free guidance dropout rate | Varies |

These parameters allow fine-tuning of the preprocessing pipeline for different training scenarios and model architectures.

Sources: [opensora/dataset/t2v_datasets.py:172-215]()

## Integration with Training Pipeline

The data preprocessing components are tightly integrated with the training pipeline:

```mermaid
sequenceDiagram
    participant Data as Data Files
    participant Dataset as T2V_dataset
    participant Sampler as LengthGroupedSampler
    participant Collate as Collate
    participant Dataloader as DataLoader
    participant Training as Training Loop

    Data->>Dataset: Load & filter
    Dataset->>Dataset: define_frame_index()
    Dataset->>Sampler: Initialize with lengths
    Training->>Dataloader: Request batch
    Dataloader->>Sampler: Get indices
    Sampler->>Dataset: __getitem__(idx)
    Dataset->>Dataset: get_data(idx)
    alt Video data
        Dataset->>Dataset: get_video(idx)
        Dataset->>Dataset: decord_read/opencv_read
    else Image data
        Dataset->>Dataset: get_image(idx)
    end
    Dataset->>Dataset: Apply transformations
    Dataset->>Dataset: Tokenize text
    Dataset->>Collate: Batch samples
    Collate->>Collate: Pad dimensions
    Collate->>Collate: Create attention masks
    Collate->>Dataloader: Return processed batch
    Dataloader->>Training: Forward batch to model
```

This integrated approach ensures efficient data preprocessing and batching for optimal training performance.

Sources: [opensora/dataset/t2v_datasets.py:216-238](), [opensora/utils/dataset_utils.py:86-97]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/T2V.md](docs/T2V.md)
- [opensora/__init__.py](opensora/__init__.py)
- [opensora/sample/caption_refiner.py](opensora/sample/caption_refiner.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [scripts/causalvae/rec_image.sh](scripts/causalvae/rec_image.sh)
- [scripts/text_condition/gpu/sample_t2v_v1_3.sh](scripts/text_condition/gpu/sample_t2v_v1_3.sh)
- [scripts/text_condition/npu/train_t2v_v1_3.sh](scripts/text_condition/npu/train_t2v_v1_3.sh)

</details>



The Training System in Open-Sora-Plan handles the training processes for the various deep learning models that power text-to-video and image-to-video generation. This document explains the architecture, workflows, configurations, and optimizations of the training system. For information about inference and generation, see [Inference System](#6).

## Overview

The Training System manages the complex task of training large diffusion models and variational autoencoders for video generation. It includes components for data processing, model optimization, distributed training, and performance optimization.

```mermaid
flowchart TD
    subgraph "Training System"
        direction TB
        subgraph "Training Workflows"
            T2V["Text-to-Video Training"]
            I2V["Image-to-Video Training"]
            VAE["VAE Training"]
        end
        
        subgraph "Core Components"
            DP["Data Processing"]
            MO["Model Optimization"]
            CP["Checkpointing"]
            MET["Metrics & Logging"]
        end
        
        subgraph "Optimizations"
            DIST["Distributed Training"]
            MP["Mixed Precision"]
            GC["Gradient Checkpointing"]
            EMA["EMA Updates"]
            SP["Sequence Parallelism"]
        end
    end
    
    DATA["Data Pipeline"] --> DP
    DP --> T2V
    DP --> I2V
    DP --> VAE
    
    T2V --> MO
    I2V --> MO
    VAE --> MO
    
    MO --> CP
    MO --> MET
    
    DIST --> MO
    MP --> MO
    GC --> MO
    EMA --> MO
    SP --> MO
    
    CP --> MODELS["Trained Models"]
```

Sources: [opensora/utils/utils.py:72-169](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

## Training Workflows

The Training System supports three main training workflows, each focused on different components of the video generation pipeline.

### Text-to-Video Training

The text-to-video training workflow teaches diffusion models to generate video content conditioned on text descriptions. It involves:

1. Loading text-video paired data
2. Encoding videos to latent space using a pre-trained VAE
3. Training the diffusion model to predict noise in the latent space
4. Applying conditioning from text embeddings

```mermaid
flowchart LR
    subgraph "Text-to-Video Training"
        direction LR
        DATA["T2V Dataset"] --> PREPROC["Preprocessing"]
        PREPROC --> VAE["VAE Encoder"]
        VAE --> LATENT["Latent Representation"]
        
        TEXT["Text Prompts"] --> TENC["Text Encoder"]
        TENC --> TEMB["Text Embeddings"]
        
        LATENT --> DIFF["Diffusion Training Loop"]
        TEMB --> DIFF
        DIFF --> MODEL["Trained Diffusion Model"]
    end
```

Sources: [docs/T2V.md:58-122](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

#### Text-to-Video Training Configuration

Training a text-to-video model requires configuring various parameters, including:

| Parameter Category | Key Parameters | Description |
|-------------------|----------------|-------------|
| **Video Properties** | `num_frames`, `max_height`, `max_width` | Controls video duration and resolution |
| **Training Control** | `train_batch_size`, `learning_rate`, `max_train_steps` | Basic training hyperparameters |
| **Model Architecture** | `model`, `text_encoder_name_1`, `ae` | Specifies model architectures to use |
| **Optimizations** | `gradient_checkpointing`, `mixed_precision`, `use_ema` | Performance optimizations |
| **Distributed Training** | `sequence parallelism`, `group_data` | Controls distributed training behavior |
| **Advanced Settings** | `prediction_type`, `snr_gamma`, `rescale_betas_zero_snr` | Fine-tuning of the diffusion process |

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh](), [docs/T2V.md:65-84]()

### Image-to-Video Training

Image-to-video training teaches models to generate videos conditioned on initial images. This training workflow is structurally similar to text-to-video training but includes additional image conditioning.

### VAE Training

The VAE training workflow teaches models to efficiently compress videos into a latent space and reconstruct them. This is critical for reducing computational requirements during both training and inference of diffusion models.

```mermaid
flowchart LR
    subgraph "VAE Training"
        direction LR
        DATA["Video Frames"] --> ENC["Encoder"]
        ENC --> LATENT["Latent Space"]
        LATENT --> DEC["Decoder"]
        DEC --> RECON["Reconstructed Frames"]
        RECON --> LOSS["Reconstruction Loss"]
        DATA --> LOSS
        LOSS --> OPT["Optimizer"]
        OPT --> ENC
        OPT --> DEC
    end
```

Sources: [scripts/causalvae/rec_image.sh]()

## Training System Architecture

The training system integrates multiple components to facilitate efficient and effective model training:

```mermaid
classDiagram
    class TrainingManager {
        +setup_data_loaders()
        +initialize_models()
        +configure_optimizers()
        +setup_distributed_training()
        +train_loop()
        +save_checkpoints()
    }
    
    class DataModule {
        +load_dataset()
        +setup_samplers()
        +create_dataloaders()
    }
    
    class ModelModule {
        +initialize_model()
        +setup_ema()
        +load_pretrained()
    }
    
    class OptimizationModule {
        +configure_optimizer()
        +setup_lr_scheduler()
        +clip_gradients()
        +update_ema()
    }
    
    class DistributedTrainingModule {
        +setup_distributed()
        +setup_sequence_parallelism()
        +synchronize_parameters()
    }
    
    TrainingManager --> DataModule
    TrainingManager --> ModelModule
    TrainingManager --> OptimizationModule
    TrainingManager --> DistributedTrainingModule
```

Sources: [opensora/utils/utils.py:72-169](), [opensora/utils/utils.py:271-307](), [scripts/text_condition/npu/train_t2v_v1_3.sh]()

## Data Processing for Training

The training system requires properly formatted data for effective training. For text-to-video models, this means paired text captions and video sequences.

### Data Format

Data is specified in a `data.txt` file with each line containing the data root and annotation file path:

```
/path/to/data_root_1,/path/to/data_json_1.json
/path/to/data_root_2,/path/to/data_json_2.json
```

Video annotation files include:
- Path to video file
- Text captions
- Resolution information
- Frame count and FPS
- Optional aesthetic ratings and crop information

Sources: [docs/T2V.md:2-56]()

### Data Processing Pipeline

```mermaid
flowchart TD
    subgraph "Data Processing Pipeline"
        DATA_TXT["data.txt File"] --> DATASET["T2V Dataset Class"]
        DATASET --> SAMPLER["LengthGroupedSampler"]
        SAMPLER --> LOADER["DataLoader"]
        LOADER --> BATCH["Training Batch"]
        BATCH --> PREPROC["Preprocess Batch"]
        PREPROC --> VAE["Encode to Latent"]
        PREPROC --> TEXT_ENC["Encode Text"]
        VAE --> TRAIN["Training Step"]
        TEXT_ENC --> TRAIN
    end
```

Sources: [docs/T2V.md:2-56]()

## Performance Optimizations

The training system includes several optimizations to improve training speed, memory efficiency, and model quality.

### Gradient Checkpointing

Gradient checkpointing trades computation for memory by recomputing intermediate activations during the backward pass rather than storing them.

```python
--gradient_checkpointing
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:35](), [opensora/utils/utils.py:72-169]()

### Mixed Precision Training

Mixed precision training uses lower precision (FP16 or BF16) where possible to reduce memory usage and increase training speed.

```python
--mixed_precision="bf16"
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:43](), [opensora/utils/utils.py:188-195]()

### Exponential Moving Average (EMA)

EMA maintains a moving average of model weights, which often results in better generalization and stability.

```python
--use_ema
--ema_start_step 0
--ema_decay 0.9999
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:48-50](), [opensora/utils/utils.py:271-282]()

### Sequence Parallelism

Sequence parallelism distributes the processing of long sequences across multiple GPUs to enable training with longer video sequences.

```python
--sp_size 8 --train_sp_batch_size 2
```

Sources: [docs/T2V.md:84-85]()

## Distributed Training

The training system supports various distributed training configurations to scale training across multiple GPUs or NPUs.

### Distributed Data Parallel (DDP)

DDP replicates the model across multiple devices and synchronizes gradients during the backward pass.

Sources: [opensora/utils/utils.py:311-344]()

### DeepSpeed Integration

DeepSpeed provides additional optimizations for distributed training, including ZeRO optimization stages.

```python
--config_file scripts/accelerate_configs/deepspeed_zero2_config.yaml
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-18]()

### Hardware Support

The training system supports both NVIDIA GPUs and Huawei NPUs with specialized optimizations for each.

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:7-15](), [scripts/text_condition/gpu/sample_t2v_v1_3.sh]()

## Training Progress Monitoring

### Logging and Metrics

The training system logs various metrics to monitor training progress, including:
- Loss values
- Gradient norms
- Learning rates
- Sample generation quality

```python
--report_to="wandb"
```

Sources: [opensora/utils/utils.py:198-239](), [scripts/text_condition/npu/train_t2v_v1_3.sh:44]()

### Checkpointing

Regular checkpointing saves model states to resume training or perform inference.

```python
--checkpointing_steps=500
--resume_from_checkpoint="latest"
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:45](), [scripts/text_condition/npu/train_t2v_v1_3.sh:51]()

## Advanced Features

### Dynamic Resolution and Duration

The training system supports training with variable video resolutions and durations to improve model generalization.

```python
--drop_short_ratio 0.0
--group_data
```

Sources: [docs/T2V.md:102-123](), [scripts/text_condition/npu/train_t2v_v1_3.sh:54](), [scripts/text_condition/npu/train_t2v_v1_3.sh:61]()

### Caption Refinement

Although primarily used during inference, the caption refiner can be integrated into the training pipeline to improve text conditioning.

Sources: [opensora/sample/caption_refiner.py]()

## Conclusion

The Training System in Open-Sora-Plan provides a comprehensive framework for training diffusion models and VAEs for video generation. It offers flexibility in configuration, extensive optimizations for performance, and support for distributed training across various hardware platforms. By understanding the components and workflows of the training system, developers can effectively train their own models for text-to-video and image-to-video generation.

---

# Page: Text-to-Video Training

# Text-to-Video Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/T2V.md](docs/T2V.md)
- [opensora/__init__.py](opensora/__init__.py)
- [opensora/dataset/t2v_datasets.py](opensora/dataset/t2v_datasets.py)
- [opensora/sample/caption_refiner.py](opensora/sample/caption_refiner.py)
- [opensora/utils/dataset_utils.py](opensora/utils/dataset_utils.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [scripts/causalvae/rec_image.sh](scripts/causalvae/rec_image.sh)
- [scripts/text_condition/gpu/sample_t2v_v1_3.sh](scripts/text_condition/gpu/sample_t2v_v1_3.sh)
- [scripts/text_condition/npu/train_t2v_v1_3.sh](scripts/text_condition/npu/train_t2v_v1_3.sh)

</details>



This document explains the training process for text-to-video models in the Open-Sora-Plan system. It covers the data pipeline, training configuration, and execution workflow for transforming text prompts into video content. For information about inference with trained models, see [Text-to-Video Generation](#6.1).

## Overview

The text-to-video training system transforms text descriptions into corresponding video content by training a diffusion model to generate video data from text prompts. The training pipeline processes data from various sources, applies transformations, and feeds it into the diffusion training loop.

```mermaid
flowchart TB
    subgraph "Data Sources"
        TXT["data.txt\n(Root path & JSON mapping)"]
        VJSON["Video JSON Annotations"]
        IJSON["Image JSON Annotations"]
        VID["Video Files (.mp4)"]
        IMG["Image Files (.jpg)"]
    end

    subgraph "Dataset Processing"
        T2V["T2V_dataset"]
        FILT["Data Filtering"]
        TRANS["Transformations"]
        TSAMP["Temporal Sampling"]
    end

    subgraph "Training Components"
        SAMP["LengthGroupedSampler"]
        COLL["Collate Function"]
        TOK["Text Tokenizers"]
        TRAIN["Training Loop"]
    end

    TXT --> T2V
    VJSON --> T2V
    IJSON --> T2V
    VID --> T2V
    IMG --> T2V
    
    T2V --> FILT
    FILT --> TRANS
    TRANS --> TSAMP
    
    TSAMP --> SAMP
    SAMP --> COLL
    TOK --> T2V
    
    COLL --> TRAIN
```

Sources: [opensora/dataset/t2v_datasets.py:172-179](), [opensora/utils/dataset_utils.py:327-365]()

## Training Data Format

The training system uses a dual file structure:

1. A `data.txt` file that lists data roots and annotation files
2. JSON/pickle annotation files that contain detailed metadata for videos and images

### Data.txt Structure

Each line in `data.txt` contains a data root path and annotation file path, separated by commas:

```
/path/to/data_root_1,/path/to/data_json_1.json
/path/to/data_root_2,/path/to/data_json_2.json
```

### Video Annotation Format

Video annotations include path, caption, resolution, frame count, and other properties:

```json
{
  "path": "video_dir/example.mp4",
  "cap": ["A descriptive caption for the video"],
  "resolution": {
    "height": 720,
    "width": 1280
  },
  "num_frames": 100,
  "fps": 24,
  "aesthetic": 5.3,
  "cut": [0, 100],
  "crop": [0, 1280, 0, 720]
}
```

### Image Annotation Format

Image annotations follow a similar structure but with image-specific attributes:

```json
{
  "path": "image_dir/example.jpg",
  "cap": ["A descriptive caption for the image"],
  "resolution": {
    "height": 512,
    "width": 683
  },
  "aesthetic": 5.3
}
```

Sources: [docs/T2V.md:2-56]()

## Dataset Pipeline

The dataset pipeline handles the loading, filtering, and processing of training data.

```mermaid
flowchart TD
    subgraph "T2V_dataset"
        INIT["__init__\nInitialize dataset parameters"]
        DEFIDX["define_frame_index\nFilter and organize data"]
        GET["__getitem__\nRetrieve sample by index"]
        GETDATA["get_data\nProcess video or image"]
        GETVID["get_video\nExtract video frames"]
        GETIMG["get_image\nProcess image data"]
    end

    subgraph "Data Filtering"
        FRES["filter_resolution\nCheck aspect ratio"]
        FCLOS["find_closest_y\nFind valid frame count"]
    end

    subgraph "Video Processing"
        DECORD["DecordDecoder\nVideo loading with Decord"]
        OPENCV["opencv_read\nVideo loading with OpenCV"]
        GETFRAME["get_actual_frame\nFrame extraction with resampling"]
    end

    subgraph "Text Processing"
        TXTPRE["text_preprocessing\nClean and format text"]
        TOK["tokenizer\nConvert text to tokens"]
    end

    INIT --> DEFIDX
    DEFIDX --> GET
    GET --> GETDATA
    GETDATA --> GETVID
    GETDATA --> GETIMG
    
    GETVID --> DECORD
    GETVID --> OPENCV
    DECORD --> GETFRAME
    OPENCV --> GETFRAME
    
    FRES --> DEFIDX
    FCLOS --> DEFIDX
    FCLOS --> GETFRAME
    
    GETVID --> TXTPRE
    GETIMG --> TXTPRE
    TXTPRE --> TOK
```

Sources: [opensora/dataset/t2v_datasets.py:172-657](), [opensora/utils/utils.py:375-391]()

### Key Dataset Components

The dataset pipeline includes several key components:

1. **T2V_dataset** - Main dataset class that processes and serves training samples
2. **Data Filtering** - Filters data based on resolution, aspect ratio, frame count
3. **Video Processing** - Handles video loading, frame extraction, and temporal sampling
4. **Text Processing** - Prepares captions for input to the text encoder

### Loading and Filtering Process

The dataset loading process starts with parsing the data.txt file and processing each annotation file:

1. The `define_frame_index` method loads and filters data based on criteria like resolution and duration
2. Data filtering applies checks for:
   - Caption availability
   - Resolution constraints
   - Aspect ratio boundaries
   - Duration requirements
   - Frame count compatibility with model architecture
3. The system tracks statistics about filtered data to report usage ratios

For videos, the system performs additional processing:
- Resampling frames to match the training FPS
- Applying speed factors to accelerate or slow down videos
- Ensuring frame counts align with model requirements
- Performing temporal cropping for long videos

Sources: [opensora/dataset/t2v_datasets.py:360-566]()

### Data Retrieval Process

When retrieving a sample during training:

1. The `__getitem__` method is called with an index
2. Based on the file type (video or image), the appropriate processing method is called
3. For videos, frames are extracted using either Decord or OpenCV
4. For images, PIL is used to load and process the image
5. Text captions are preprocessed and tokenized
6. All data is returned in a dictionary format with pixel values and text tokens

The system includes fallback mechanisms to handle errors during data retrieval by selecting an alternative sample with the same shape.

Sources: [opensora/dataset/t2v_datasets.py:226-358]()

## Batching and Sampling

The system uses specialized sampling and batching strategies to optimize training efficiency.

```mermaid
flowchart LR
    subgraph "Data Sampling"
        LGSAMPLER["LengthGroupedSampler"]
        GLENS["get_length_grouped_indices"]
        GROUP["group_data_fun\nGroup by dimensions"]
        SPLIT["split_to_even_chunks\nDistribute batches"]
    end

    subgraph "Batch Processing"
        COLLATE["Collate\nCombine samples"]
        PROCESS["process\nPad to uniform size"]
        PAD["pad_to_multiple\nPad dimensions"]
    end

    LGSAMPLER --> GLENS
    GLENS --> GROUP
    GLENS --> SPLIT
    
    COLLATE --> PROCESS
    PROCESS --> PAD
```

Sources: [opensora/utils/dataset_utils.py:53-178](), [opensora/utils/dataset_utils.py:327-365]()

### Length-Grouped Sampling

The `LengthGroupedSampler` organizes data points of similar dimensions (duration, height, width) into batches. This approach:

- Minimizes padding within batches
- Improves computational efficiency
- Enables training on variable-sized data

The sampler works by:
1. Grouping items with the same dimensions
2. Sorting groups by frequency (most common first)
3. Randomizing order within groups
4. Creating "megabatches" for distributed training
5. Distributing batches across GPUs

When the `group_data` option is enabled, the system ensures each batch contains samples of identical dimensions, which significantly improves training throughput.

Sources: [opensora/utils/dataset_utils.py:260-324]()

### Batch Collation

The `Collate` class handles combining individual samples into batches:

1. Gathers pixel values and text tokens from individual samples
2. Determines the maximum dimensions in the batch
3. Pads each sample to match these dimensions
4. Creates attention masks for valid regions
5. Stacks samples into tensor batches

For efficient processing, dimensions are padded to multiples of model stride values, ensuring compatibility with the model architecture.

Sources: [opensora/utils/dataset_utils.py:53-178]()

## Training Configuration

The text-to-video training system is highly configurable to accommodate different video dimensions, durations, and training strategies.

### Key Training Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|---------------|
| `num_frames` | Target video frame count | 29, 61, 93 |
| `max_height`/`max_width` | Maximum video dimensions | 640x480, 352x640 |
| `force_resolution` | Use fixed resolution | `True`/`False` |
| `max_hxw`/`min_hxw` | Resolution area bounds | 262144, 65536 |
| `drop_short_ratio` | Filter short videos | 0.0-1.0 |
| `speed_factor` | Video acceleration factor | 1.0-5.0 |
| `group_data` | Group similar dimensions | `True`/`False` |
| `train_batch_size` | Samples per device | 1-8 |
| `sp_size` | Sequence parallelism size | 1, 4, 8 |
| `ae_stride_t` | VAE temporal stride | 4, 8 |
| `hw_stride` | Resolution stride | 32, 64 |

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-66](), [docs/T2V.md:65-114]()

### Training Strategies

The system supports several training strategies:

1. **Fixed Resolution Training** - All videos trained at a specific resolution
   ```
   --max_height 480 --max_width 640 --force_resolution
   ```

2. **Fixed Duration Training** - All videos with a specific frame count
   ```
   --num_frames 93 --drop_short_ratio 1.0
   ```

3. **Variable Duration Training** - Supports different video lengths
   ```
   --drop_short_ratio 0.0 --group_data
   ```

4. **Variable Resolution Training** - Supports different video resolutions
   ```
   --max_hxw 262144 --min_hxw 65536 --group_data
   ```

5. **Bucketed Training** - Combines variable duration and resolution
   ```
   --max_hxw 262144 --min_hxw 65536 --group_data --num_frames 93 --drop_short_ratio 0.0
   ```

Sources: [docs/T2V.md:93-122]()

## Training Process

The overall training process combines the data pipeline with model architecture to train the text-to-video diffusion model.

```mermaid
sequenceDiagram
    participant DL as DataLoader
    participant DS as T2V_dataset
    participant PR as Prompt Refiner (optional)
    participant TE as Text Encoder
    participant DM as Diffusion Model
    participant VAE as VAE Encoder
    participant OPT as Optimizer

    DL->>DS: Request batch
    DS->>DS: Load videos/images
    DS->>DS: Apply transformations
    DS->>TE: Tokenize captions
    TE->>DS: Return text embeddings
    DS->>DL: Return batch

    DL->>VAE: Encode pixel values
    VAE->>DL: Return latent representations
    
    DL->>DM: Forward pass (latents, text_embeddings)
    DM->>DM: Compute diffusion loss
    DM->>OPT: Backward pass
    OPT->>DM: Update weights
```

Sources: [opensora/dataset/t2v_datasets.py:172-657](), [opensora/sample/caption_refiner.py:1-37]()

### Training Steps

The text-to-video training process involves these key steps:

1. **Data Loading**:
   - Videos are loaded from specified paths
   - Frames are extracted at the target FPS
   - Temporal sampling selects frame sequences of appropriate length
   - Images are processed and prepared

2. **Text Processing**:
   - Captions are cleaned and preprocessed
   - Text is tokenized using the specified tokenizer(s)
   - Classifier-free guidance is applied (empty text with probability `cfg`)

3. **Diffusion Training**:
   - VAE encodes video frames into latent space
   - Diffusion model predicts noise added to latents
   - Loss is computed based on prediction type (v-prediction, epsilon)
   - Model weights are updated via optimizer

4. **Checkpoint Saving**:
   - Model weights are saved at specified intervals
   - EMA model is maintained and saved

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-66]()

## Distributed Training

The Open-Sora-Plan supports distributed training through sequence parallelism to efficiently handle large video datasets.

```mermaid
flowchart TD
    subgraph "Distributed Training"
        ACCEL["Accelerate Launch"]
        DS["DeepSpeed"]
        DIST["Distributed Data Parallel"]
        SP["Sequence Parallelism"]
    end

    subgraph "GPU 0"
        G0["Video Frames 0-T/N"]
    end

    subgraph "GPU 1"
        G1["Video Frames T/N-(2T)/N"]
    end

    subgraph "GPU N-1"
        GN["Video Frames (N-1)T/N-T"]
    end

    ACCEL --> DS
    DS --> DIST
    DIST --> SP
    
    SP --> G0
    SP --> G1
    SP --> GN
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-19]()

### Sequence Parallelism

Sequence parallelism splits video frames across multiple GPUs, allowing each GPU to process a portion of the temporal sequence:

- The `sp_size` parameter defines how many GPUs share computation for a single sample
- The `train_sp_batch_size` parameter defines the batch size per model parallel group
- When enabled, the computation for a single video is distributed across multiple GPUs
- This approach enables training with longer videos that wouldn't fit on a single GPU

Example configuration:
```
--sp_size 8 --train_sp_batch_size 2
```
This configuration runs with a batch size of 2 across 8 GPUs on the same node.

Sources: [docs/T2V.md:83-84]()

## Example Training Workflows

Here are some common training workflows for different scenarios:

### Basic Training Command

```bash
accelerate launch \
    --config_file scripts/accelerate_configs/deepspeed_zero2_config.yaml \
    opensora/train/train_t2v_diffusers.py \
    --model OpenSoraT2V_v1_3-2B/122 \
    --text_encoder_name_1 google/mt5-xxl \
    --data "scripts/train_data/video_data.txt" \
    --ae WFVAEModel_D8_4x8x8 \
    --ae_path "/path/to/vae/weights" \
    --num_frames 93 \
    --max_height 352 \
    --max_width 640 \
    --train_batch_size=1 \
    --gradient_accumulation_steps=1 \
    --learning_rate=1e-5 \
    --mixed_precision="bf16" \
    --output_dir="output_directory"
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:17-66]()

### Training with Variable Resolutions and Durations

For training with bucketed variable resolutions and durations:

```bash
accelerate launch \
    opensora/train/train_t2v_diffusers.py \
    --max_hxw 262144 --min_hxw 65536 \
    --group_data \
    --num_frames 93 --drop_short_ratio 0.0 \
    --other_parameters...
```

Sources: [docs/T2V.md:117-122]()

### Resuming Training from Checkpoint

To resume training from the latest checkpoint:

```bash
accelerate launch \
    opensora/train/train_t2v_diffusers.py \
    --resume_from_checkpoint="latest" \
    --output_dir="same_output_directory" \
    --other_parameters...
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:51]()

### Fine-tuning from Pre-trained Weights

To start training from pre-trained weights:

```bash
accelerate launch \
    opensora/train/train_t2v_diffusers.py \
    --pretrained "/path/to/pretrained/checkpoint" \
    --output_dir="new_output_directory" \
    --other_parameters...
```

Sources: [scripts/text_condition/npu/train_t2v_v1_3.sh:55]()

## Conclusion

The text-to-video training system in Open-Sora-Plan provides a flexible and scalable approach to training diffusion models that can generate videos from text descriptions. By configuring the various parameters, you can adapt the training process to different video dimensions, durations, and hardware capabilities.

Key features of the system include:
- Support for both video and image training data
- Flexible resolution and duration configuration
- Efficient batching with length-grouped sampling
- Distributed training with sequence parallelism
- Comprehensive data filtering and processing

For information on how to generate videos using the trained models, refer to [Text-to-Video Generation](#6.1).

---

# Page: Image-to-Video Training

# Image-to-Video Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/I2V.md](docs/I2V.md)
- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/models/diffusion/opensora_v1_3/modeling_inpaint.py](opensora/models/diffusion/opensora_v1_3/modeling_inpaint.py)
- [opensora/models/diffusion/opensora_v1_3/modeling_opensora.py](opensora/models/diffusion/opensora_v1_3/modeling_opensora.py)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/train/train_inpaint.py](opensora/train/train_inpaint.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/gpu/train_inpaint_v1_3.sh](scripts/text_condition/gpu/train_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/train_inpaint_v1_3.sh](scripts/text_condition/npu/train_inpaint_v1_3.sh)

</details>



Image-to-Video training in Open-Sora-Plan refers to the process of training diffusion models to generate videos from one or more input images, along with a text prompt. This page documents the architecture, training methodology, and implementation details of the Image-to-Video (I2V) training system in the Open-Sora-Plan project. For information about Text-to-Video training, see [Text-to-Video Training](#5.1).

## Architecture Overview

The Image-to-Video model in Open-Sora-Plan is implemented as an inpainting model that treats video as a sequence of frames. The model learns to "fill in" the missing frames based on provided conditional frames and text prompts.

```mermaid
graph TD
    subgraph "Input"
        TP["Text Prompt"]
        CI["Conditional Images"]
        MT["Mask Type"]
    end
    
    subgraph "Processing"
        MP["MaskProcessor"]
        MC["MaskCompressor"]
        NA["GaussianNoiseAdder"]
        VAE["WFVAE Encoder"]
    end
    
    subgraph "Model"
        TE["Text Encoder"]
        DM["OpenSoraInpaint_v1_3"]
    end
    
    subgraph "Output"
        GV["Generated Video"]
    end
    
    CI --> MP
    MT --> MP
    MP --> |"Masked Pixel Values"| VAE
    MP --> |"Mask"| MC
    VAE --> |"Latent Representation"| DM
    MC --> |"Compressed Mask"| DM
    TP --> TE
    TE --> |"Text Embeddings"| DM
    NA --> |"Optional Noise"| VAE
    DM --> GV
```

Sources: [opensora/sample/pipeline_inpaint.py:87-158](), [opensora/utils/mask_utils.py:120-167](), [opensora/models/diffusion/opensora_v1_3/modeling_inpaint.py:22-113]()

## Mask Types and Processing

Open-Sora-Plan v1.3 supports six different mask types for training and inference:

```mermaid
graph TD
    subgraph "Mask Types"
        T2V["MaskType.t2iv (All frames masked)"]
        I2V["MaskType.i2v (Keep first frame)"]
        TRAN["MaskType.transition (Keep first and last frames)"]
        CONT["MaskType.continuation (Keep first N frames)"]
        CLEAR["MaskType.clear (No masking)"]
        RAND["MaskType.random_temporal (Random frame selection)"]
    end
    
    subgraph "Example Patterns"
        T2V_PAT["T2V: [1,1,1,1,1,1] (white=masked)"]
        I2V_PAT["I2V: [0,1,1,1,1,1] (black=kept)"]
        TRAN_PAT["Transition: [0,1,1,1,1,0]"]
        CONT_PAT["Continuation: [0,0,0,1,1,1]"]
        CLEAR_PAT["Clear: [0,0,0,0,0,0]"]
        RAND_PAT["Random: [0,1,0,1,0,1]"]
    end
    
    T2V --> T2V_PAT
    I2V --> I2V_PAT
    TRAN --> TRAN_PAT
    CONT --> CONT_PAT
    CLEAR --> CLEAR_PAT
    RAND --> RAND_PAT
```

In the patterns above, 0 (black) indicates frames that are kept (unmasked) and 1 (white) indicates frames that are masked and need to be generated by the model.

The mask processing is handled by several specialized classes:

```mermaid
classDiagram
    class MaskType {
        <<enumeration>>
        t2iv
        i2v
        transition
        continuation
        clear
        random_temporal
    }
    
    class BaseMaskGenerator {
        <<abstract>>
        +create_system_mask()
        +process()*
        +__call__()
    }
    
    class MaskProcessor {
        +mask_generators
        +init_mask_generators()
        +get_mask()
        +__call__()
    }
    
    class MaskCompressor {
        +ae_stride_h
        +ae_stride_w
        +ae_stride_t
        +__call__()
    }
    
    class GaussianNoiseAdder {
        +mean
        +std
        +clear_ratio
        +add_noise()
        +__call__()
    }
    
    BaseMaskGenerator <|-- T2IVMaskGenerator
    BaseMaskGenerator <|-- I2VMaskGenerator
    BaseMaskGenerator <|-- TransitionMaskGenerator
    BaseMaskGenerator <|-- ContinuationMaskGenerator
    BaseMaskGenerator <|-- ClearMaskGenerator
    BaseMaskGenerator <|-- RandomTemporalMaskGenerator
    
    MaskProcessor --> BaseMaskGenerator: uses
    MaskProcessor --> MaskType: references
```

Sources: [opensora/utils/mask_utils.py:20-27](), [opensora/utils/mask_utils.py:51-167](), [opensora/utils/mask_utils.py:168-194](), [opensora/utils/mask_utils.py:195-219]()

## Model Architecture

The Image-to-Video model in Open-Sora-Plan v1.3 is implemented as `OpenSoraInpaint_v1_3`, which extends the base `OpenSoraT2V_v1_3` architecture with additional components for handling masked inputs:

```mermaid
classDiagram
    class OpenSoraT2V_v1_3 {
        +pos_embed
        +transformer_blocks
        +adaln_single
        +caption_projection
        +forward()
    }
    
    class OpenSoraInpaint_v1_3 {
        +pos_embed_masked_hidden_states
        +pos_embed_mask
        +vae_scale_factor_t
        +_init_patched_inputs_for_inpainting()
        +_operate_on_patched_inputs()
    }
    
    OpenSoraT2V_v1_3 <|-- OpenSoraInpaint_v1_3
```

The inpainting model adds specialized components to process:
1. The original latent input
2. The masked conditional latent input
3. The binary mask indicating which frames need to be generated

Sources: [opensora/models/diffusion/opensora_v1_3/modeling_inpaint.py:22-140](), [opensora/models/diffusion/opensora_v1_3/modeling_opensora.py:26-289]()

## Noise Injection for Conditional Images

To improve the generalization capability of the I2V model and achieve a greater range of motion, Open-Sora-Plan v1.3 implements a noise injection strategy for conditional images:

```mermaid
flowchart LR
    CI["Conditional Image"] --> NA["GaussianNoiseAdder"]
    NS["Noise Strength Parameter"] --> NA
    NA --> NCI["Noisy Conditional Image"]
    NCI --> VAE["VAE Encoder"]
    VAE --> LR["Latent Representation"]
    LR --> DM["Diffusion Model"]
```

The noise injection:
- Adds controlled randomness to the input conditions
- Helps the model learn to generate diverse motions from similar starting points
- Can be tuned with a noise strength parameter during both training and inference

Sources: [docs/Report-v1.3.0.md:435-437](), [opensora/utils/mask_utils.py:205-219](), [opensora/sample/pipeline_inpaint.py:424-425]()

## Progressive Training Strategy

Open-Sora-Plan v1.3 employs a progressive training strategy for the Image-to-Video model. The training process gradually increases the difficulty of the inpainting task:

```mermaid
flowchart TD
    S1["Stage 1: Lower Resolution 320x320"] --> |"Increasing difficulty"| S2["Stage 2: Higher Resolution 480x480/640x352"]
    
    subgraph "Stage 1 Steps"
        S1_1["Step 1: t2v 10%, continuation 40%, random 40%, clear 10% (50% frames retained)"]
        S1_2["Step 2: t2v 10%, continuation 40%, random 40%, clear 10% (25% frames retained)"]
        S1_3["Step 3: t2v 10%, continuation 40%, random 40%, clear 10% (12.5% frames retained)"]
        S1_4["Step 4: t2v 10%, continuation 25%, random 60%, clear 5% (12.5% frames retained)"]
        S1_5["Step 5: t2v 10%, continuation 25%, random 60%, clear 5% (continue training)"]
        S1_6["Step 6: t2v 10%, continuation 10%, random 20%, i2v 40%, transition 20%"]
        S1_7["Step 7: t2v 5%, continuation 5%, random 10%, i2v 40%, transition 40%"]
    end
    
    subgraph "Stage 2"
        S2_1["t2v 5%, continuation 5%, random 10%, i2v 40%, transition 40% (higher quality data)"]
    end
    
    S1 --> S1_1
    S1_1 --> S1_2
    S1_2 --> S1_3
    S1_3 --> S1_4
    S1_4 --> S1_5
    S1_5 --> S1_6
    S1_6 --> S1_7
    S1_7 --> S2
    S2 --> S2_1
```

This progressive approach helps the model gradually learn different aspects of the image-to-video generation task, starting with simpler tasks and moving to more complex ones.

Sources: [docs/Report-v1.3.0.md:407-426]()

## Training Implementation

The training process for Image-to-Video models involves several key components:

### Training Pipeline

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        DP["Dataset Loading"]
        MP["Mask Processing"]
        VE["VAE Encoding"]
        DT["Diffusion Training"]
    end
    
    subgraph "Mask Processing"
        MM["Mask Matrix Generation"]
        MC["MaskCompressor"]
        NA["GaussianNoiseAdder"]
    end
    
    DP --> |"Video Frames"| MP
    MP --> MM
    MM --> MC
    MC --> NA
    NA --> VE
    VE --> DT
```

For each training sample, the following steps are performed:

1. Load a video sample from the dataset
2. Apply a random mask type according to the training strategy
3. Process the mask to create masked pixel values
4. Optionally add noise to unmasked frames (controlled by `--add_noise_to_condition`)
5. Encode both the masked pixel values and mask using the VAE
6. Train the diffusion model to predict the original frames

Sources: [opensora/train/train_inpaint.py:93-604]()

### Training Configuration

The training configuration specified in the shell scripts includes important parameters:

| Parameter | Description |
|-----------|-------------|
| `--model` | Model architecture specification (e.g., `OpenSoraInpaint_v1_3-2B/122`) |
| `--ae` | VAE model specification (e.g., `WFVAEModel_D8_4x8x8`) |
| `--mask_config` | Path to the mask configuration file |
| `--add_noise_to_condition` | Flag to enable noise addition to conditional frames |
| `--default_text_ratio` | Ratio of samples to replace text with default text (for cases when users provide images without text) |
| `--num_frames` | Number of frames to generate (93 in current implementation) |
| `--max_hxw` | Maximum resolution (height × width) |
| `--sparse1d` and `--sparse_n` | Parameters for Skiparse Attention |
| `--prediction_type` | Type of prediction target (v_prediction in current implementation) |

Sources: [scripts/text_condition/npu/train_inpaint_v1_3.sh:1-73](), [scripts/text_condition/gpu/train_inpaint_v1_3.sh:1-71]()

### Mask Configuration

The `mask_config.yaml` file specifies the distribution of different mask types during training:

| Parameter | Description |
|-----------|-------------|
| `min_clear_ratio` | Minimum ratio of frames to retain during continuation and random masking |
| `max_clear_ratio` | Maximum ratio of frames to retain during continuation and random masking |
| `mask_type_ratio_dict_video` | Distribution of mask types for video data (t2v, i2v, transition, continuation, clear, random_temporal) |
| `mask_type_ratio_dict_image` | Distribution of mask types for image data (t2v, clear) |

Sources: [docs/I2V.md:29-37]()

## Inference Pipeline

The inference pipeline for Image-to-Video generation is implemented in `OpenSoraInpaintPipeline` which extends the base `OpenSoraPipeline`:

```mermaid
classDiagram
    class OpenSoraPipeline {
        +vae
        +text_encoder
        +tokenizer
        +transformer
        +scheduler
        +encode_prompt()
        +__call__()
    }
    
    class OpenSoraInpaintPipeline {
        +mask_processor
        +mask_compressor
        +noise_adder
        +check_inputs()
        +get_resize_transform()
        +get_video_transform()
        +get_mask_type_cond_indices()
        +get_masked_pixel_values_mask()
        +__call__()
    }
    
    OpenSoraPipeline <|-- OpenSoraInpaintPipeline
```

The inpainting pipeline adds specialized methods to:
1. Process conditional images or video frames
2. Generate appropriate masks based on the specified mask type
3. Apply optional noise to conditional frames (controlled by `noise_strength` parameter)
4. Handle different mask types for various image-to-video tasks

Sources: [opensora/sample/pipeline_inpaint.py:87-606](), [opensora/utils/sample_utils.py:142-151]()

### Inference Parameters

Key parameters for Image-to-Video inference:

| Parameter | Description |
|-----------|-------------|
| `--model_type` | Set to "inpaint" or "i2v" for Image-to-Video inference |
| `--height` and `--width` | Output video dimensions (e.g., 352x640) |
| `--crop_for_hw` | Flag to use fixed resolution mode |
| `--max_hxw` | Maximum resolution when not using fixed resolution |
| `--text_prompt` | Path to file containing text prompts |
| `--conditional_pixel_values_path` | Path to file with conditional image paths |
| `--mask_type` | Optional specification of mask type (auto-determined if not specified) |
| `--noise_strength` | Strength of noise added to conditional frames (0.0-1.0) |

Sources: [scripts/text_condition/npu/sample_inpaint_v1_3.sh:1-32](), [scripts/text_condition/gpu/sample_inpaint_v1_3.sh:1-28](), [docs/I2V.md:64-71]()

## Usage Examples

For Image-to-Video inference, users need to prepare two files:
1. A text file with prompts (one per line)
2. A text file with paths to conditional images (one per line)

Each line in these files corresponds to a separate inference task. For conditional image paths:
- Single image path for I2V tasks
- Two comma-separated image paths for Transition tasks
- Multiple comma-separated image paths for Random Temporal tasks
- Video path for Continuation tasks

The mask type is automatically determined based on input, but can be overridden with `--mask_type`.

Sources: [docs/I2V.md:73-91]()

---

# Page: VAE Training

# VAE Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/train/train_causalvae.py](opensora/train/train_causalvae.py)
- [scripts/causalvae/train.sh](scripts/causalvae/train.sh)

</details>



This document details the process of training Variational Autoencoders (VAEs) in the Open-Sora-Plan system. VAEs are crucial components that handle video compression and decompression, serving as the encoder and decoder layers that convert between pixel space and latent space. For information about how VAEs are used during inference, see [Core Components: Variational Autoencoders](#3.1).

## 1. Overview of VAE Training

The VAE training system in Open-Sora-Plan is designed for distributed training of video VAE models. The system supports training multiple VAE architectures, including CausalVideoVAE and WFVAE (Wavelet Frequency VAE), using an adversarial training approach with a discriminator.

```mermaid
flowchart TB
    subgraph "Input"
        VP["Video Frames"]
    end
    
    subgraph "VAE Model"
        EN["Encoder"] --> LR["Latent Representation"]
        LR --> DE["Decoder"]
        DE --> RV["Reconstructed Video"]
    end
    
    subgraph "Loss Calculation"
        R["Reconstruction Loss"]
        KL["KL Divergence"]
        PL["Perceptual Loss"]
        DL["Discriminator Loss"]
        WL["Wavelet Loss"]
    end
    
    subgraph "Optimization"
        GL["Generator Optimization"]
        DIS["Discriminator Optimization"]
    end
    
    VP --> EN
    RV --> R
    VP --> R
    LR --> KL
    RV --> PL
    VP --> PL
    RV --> DL
    VP --> DL
    RV --> WL
    VP --> WL
    
    R --> GL
    KL --> GL
    PL --> GL
    DL --> GL
    WL --> GL
    
    DL --> DIS
```

Sources: [opensora/train/train_causalvae.py:210-568](), [scripts/causalvae/train.sh:1-47]()

## 2. VAE Training Components

The VAE training system consists of several key components that work together to train the model effectively.

```mermaid
classDiagram
    class TrainVideoDataset {
        +video_path
        +sequence_length
        +resolution
        +sample_rate
        +__getitem__(idx)
    }
    
    class VAEModel {
        +encoder
        +decoder
        +encode(x)
        +decode(z)
    }
    
    class Discriminator {
        +LPIPSWithDiscriminator3D
        +forward(real, fake)
    }
    
    class Trainer {
        +model
        +disc
        +gen_optimizer
        +disc_optimizer
        +train_loop()
        +validation()
    }
    
    TrainVideoDataset --> Trainer: provides data
    VAEModel --> Trainer: main model
    Discriminator --> Trainer: adversarial training
```

Sources: [opensora/train/train_causalvae.py:26-32](), [opensora/train/train_causalvae.py:264-289]()

### 2.1 Supported VAE Models

The system supports multiple VAE architectures:

| Model Name | Description | Key Features |
|------------|-------------|--------------|
| CausalVideoVAE | Basic video VAE with causal structure | Temporal compression, autoregressive prior |
| WFVAE | Wavelet Frequency VAE | Enhanced frequency decomposition, better detail preservation |

Sources: [opensora/train/train_causalvae.py:226-233](), [scripts/causalvae/train.sh:25-26]()

### 2.2 Discriminator

The VAE training uses an adversarial approach with a discriminator component:

```mermaid
flowchart LR
    subgraph "Discriminator Components"
        PL["LPIPS Perceptual Loss"]
        AD["Adversarial Discriminator"]
        KL["KL Divergence Regularization"]
    end
    
    VAE["VAE Model"] --> RV["Reconstructed Video"]
    RV --> PL
    RV --> AD
    VAE --> KL
    
    PL --> TL["Total Loss"]
    AD --> TL
    KL --> TL
```

Sources: [opensora/train/train_causalvae.py:266-278](), [scripts/causalvae/train.sh:44-45]()

## 3. Training Process

### 3.1 Initialization

The training process begins with initialization of the models, optimizers, and datasets:

```mermaid
flowchart TB
    subgraph "Setup"
        DDP["Distributed Data Parallel Setup"]
        MS["Model Selection/Loading"]
        DS["Discriminator Setup"]
        OPT["Optimizer Configuration"]
    end
    
    subgraph "Dataset Preparation"
        TD["Train Dataset"]
        VD["Validation Dataset"]
        DL["DataLoader Configuration"]
    end
    
    DDP --> MS
    MS --> DS
    DS --> OPT
    TD --> DL
    VD --> DL
    DL --> TL["Training Loop"]
```

Sources: [opensora/train/train_causalvae.py:41-44](), [opensora/train/train_causalvae.py:292-325]()

### 3.2 Training Loop

The training loop alternates between training the generator (VAE) and the discriminator:

```mermaid
flowchart TB
    subgraph "For each epoch"
        direction LR
        subgraph "For each batch"
            direction TB
            IP["Process Input Video"]
            FP["Forward Pass through VAE"]
            
            subgraph "Alternate Steps"
                direction LR
                GS["Generator Step"] --> DS["Discriminator Step"]
                DS --> GS
            end
            
            VA["Validation (periodically)"]
            CP["Checkpoint (periodically)"]
        end
    end
    
    IP --> FP
    FP --> GS
    FP --> DS
    GS --> VA
    DS --> VA
    VA --> CP
```

Sources: [opensora/train/train_causalvae.py:419-566]()

During training, the system alternates between updating the generator (VAE) and the discriminator:

1. **Generator Step**: Updates the VAE model to minimize reconstruction loss, KL divergence, perceptual loss, and fool the discriminator.
2. **Discriminator Step**: Updates the discriminator to better distinguish between real and reconstructed videos.

Sources: [opensora/train/train_causalvae.py:424-512]()

### 3.3 Validation

Periodically, the model is evaluated on a validation dataset to track training progress:

```mermaid
flowchart LR
    subgraph "Validation Process"
        VM["Validation Model"] --> VI["Process Validation Inputs"]
        VI --> FP["Forward Pass"]
        FP --> MC["Metrics Calculation"]
        MC --> LOG["Log Results"]
    end
    
    subgraph "Metrics"
        PSNR["PSNR (Peak Signal-to-Noise Ratio)"]
        LPIPS["LPIPS (Learned Perceptual Image Patch Similarity)"]
        VL["Video Logging"]
    end
    
    MC --> PSNR
    MC --> LPIPS
    MC --> VL
```

Sources: [opensora/train/train_causalvae.py:134-192](), [opensora/train/train_causalvae.py:516-545]()

## 4. Configuration Options

The VAE training system offers numerous configuration options to customize the training process:

| Parameter Group | Key Parameters | Description |
|-----------------|---------------|------------|
| Training Setup | `--exp_name`, `--epochs`, `--batch_size`, `--lr` | Basic training configuration |
| Model Configuration | `--model_name`, `--model_config` | Specifies which VAE model to use |
| Data Configuration | `--video_path`, `--num_frames`, `--resolution`, `--sample_rate` | Defines how video data is processed |
| Loss Configuration | `--disc_cls`, `--disc_weight`, `--kl_weight`, `--perceptual_weight`, `--wavelet_loss` | Configures the various loss components |
| Validation | `--eval_steps`, `--eval_video_path`, `--eval_batch_size` | Controls validation process |
| Optimization | `--ema`, `--ema_decay`, `--mix_precision` | Advanced optimization settings |

Sources: [opensora/train/train_causalvae.py:571-652](), [scripts/causalvae/train.sh:15-47]()

### 4.1 Example Configuration

Here's an example configuration for training a WFVAE model:

```
--exp_name TRAIN 
--video_path /path/to/training/videos
--eval_video_path /path/to/validation/videos
--model_name WFVAE 
--model_config wfvae_4dim.json
--resolution 256 
--num_frames 25 
--batch_size 1 
--lr 0.00001 
--epochs 4 
--disc_start 0 
--perceptual_weight 1.0 
--loss_type l1 
--wavelet_loss 
--wavelet_weight 0.1
```

Sources: [scripts/causalvae/train.sh:15-47]()

## 5. Loss Functions

The VAE training uses multiple loss components to achieve high-quality video compression and reconstruction:

| Loss Component | Purpose | Configuration Parameter |
|----------------|---------|-------------------------|
| Reconstruction Loss | Measures pixel-wise difference between input and reconstructed video | `--loss_type` |
| KL Divergence | Regularizes the latent space for better sampling | `--kl_weight` |
| Perceptual Loss | Measures perceptual similarity using LPIPS | `--perceptual_weight` |
| Adversarial Loss | Improves perceptual quality using GAN-based training | `--disc_weight` |
| Wavelet Loss | Enforces frequency domain consistency (WFVAE only) | `--wavelet_weight` |

Sources: [opensora/train/train_causalvae.py:452-462](), [scripts/causalvae/train.sh:42-47]()

## 6. Performance Evaluation

The VAE models are evaluated using the following metrics:

1. **PSNR (Peak Signal-to-Noise Ratio)**: Measures the pixel-level reconstruction quality
2. **LPIPS (Learned Perceptual Image Patch Similarity)**: Measures perceptual similarity between original and reconstructed videos
3. **Visual Inspection**: Sample videos are logged periodically to visually assess quality

The evaluation process is performed both during training (on a validation set) and can be run separately on test data.

Sources: [opensora/train/train_causalvae.py:171-184](), [opensora/train/train_causalvae.py:523-535]()

## 7. Distributed Training

The system supports distributed training across multiple GPUs using PyTorch's DistributedDataParallel (DDP):

```mermaid
flowchart TB
    subgraph "Multi-GPU Training"
        GPU1["GPU 0"] 
        GPU2["GPU 1"]
        GPU3["GPU 2"]
        GPU4["GPU 3"]
    end
    
    subgraph "DDP Framework"
        DDPS["DDP Setup"]
        DDPM["Model Synchronization"]
        DDPO["Gradient Aggregation"]
    end
    
    DDPS --> GPU1
    DDPS --> GPU2
    DDPS --> GPU3
    DDPS --> GPU4
    
    GPU1 --> DDPM
    GPU2 --> DDPM
    GPU3 --> DDPM
    GPU4 --> DDPM
    
    DDPM --> DDPO
```

Sources: [opensora/train/train_causalvae.py:41-44](), [opensora/train/train_causalvae.py:282-285](), [scripts/causalvae/train.sh:17-20]()

This distributed approach allows efficient scaling of the training process across multiple GPUs, significantly reducing training time for the computationally intensive VAE models.

---

# Page: Inference System

# Inference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)

</details>



The Inference System in Open-Sora-Plan is responsible for generating high-quality videos from text prompts or images using the trained diffusion models. This document details the architecture, components, and usage of the inference pipeline that enables video generation. For information about the training process, see [Training System](#5).

## 1. Overview

The Inference System provides a complete pipeline for converting text prompts or input images into coherent, high-quality videos. It orchestrates multiple components including text encoding, prompt refinement, diffusion sampling, and video decoding to produce the final output.

```mermaid
flowchart TD
    subgraph "Inference System"
        direction LR
        TP["Text Prompt"] --> PR["Prompt Refiner"]
        PR --> TE["Text Encoder"]
        TE --> TE_E["Text Embeddings"]
        TE_E --> DM["Diffusion Model"]
        
        II["Input Image"] --> IP["Image Preprocessing"]
        IP --> VAE_E["VAE Encoder"]
        VAE_E --> LR1["Latent Representation"]
        LR1 --> DM
        
        DM --> LR2["Latent Representation"]
        LR2 --> VAE_D["VAE Decoder"]
        VAE_D --> GV["Generated Video"]
        
        GV --> VE["Video Enhancement"]
        VE --> FV["Final Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:21-152]()

## 2. Key Components

### 2.1 Pipeline Initialization

The inference pipeline is initialized using the `prepare_pipeline` function which sets up all necessary components for video generation:

```mermaid
classDiagram
    class inference_pipeline {
        +load_models()
        +setup_scheduler()
        +configure_parameters()
        +prepare_prompt_processing()
    }
    
    class Pipeline {
        +__call__(prompt, negative_prompt, num_frames, etc)
        +encode_prompt()
        +sample_latents()
        +decode_latents()
    }
    
    class OpenSoraCaptionRefiner {
        +get_refiner_output(prompt)
        +process_prompt()
    }
    
    class VEnhancer {
        +enhance_a_video(videos, prompt, scale, fps, steps)
    }
    
    inference_pipeline -- Pipeline : initializes
    Pipeline -- OpenSoraCaptionRefiner : may use
    Pipeline -- VEnhancer : may use for post-processing
```

Sources: [opensora/serve/gradio_web_server.py:196-200]()

### 2.2 Generation Function

The main `generate` function encapsulates the video generation process:

1. Seeds the random number generator for reproducibility
2. Applies prompt refinement if enabled
3. Calls the pipeline with appropriate parameters
4. Applies optional video enhancement
5. Saves the output and returns the file path

Sources: [opensora/serve/gradio_web_server.py:22-152]()

## 3. Generation Process

### 3.1 Prompt Processing Flow

```mermaid
flowchart LR
    subgraph "Prompt Processing"
        P["Raw Prompt"] --> |Optional| CR["Caption Refiner"]
        CR --> FP["Formatted Prompt"]
        FP --> PP["Positive Prompt Template"]
        NP["Negative Prompt Template"] --> PL["Pipeline"]
        PP --> PL
    end
```

Sources: [opensora/serve/gradio_web_server.py:45-50](), [opensora/serve/gradio_utils.py:10-17]()

### 3.2 Generation Parameters

The inference system accepts several key parameters that control the generation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| prompt | Text description of the desired video | (Required) |
| seed | Random seed for reproducibility | 0 |
| num_frames | Number of frames to generate | 29 |
| num_samples | Number of videos to generate in one batch | 1 |
| guidance_scale | Controls adherence to the prompt (higher = more faithful) | 4.5 |
| num_inference_steps | Controls generation quality (higher = better quality) | 25 |
| randomize_seed | Whether to randomize the seed | False |

Sources: [opensora/serve/gradio_web_server.py:24-32]()

## 4. Diffusion Sampling

The core of the inference system is the diffusion sampling process, which iteratively refines latent representations to transform random noise into coherent video content based on the provided prompts.

```mermaid
flowchart TD
    subgraph "Diffusion Sampling Process"
        direction LR
        RNG["Random Number Generator"] --> Noise["Initial Noise"]
        Noise --> |"Iteration 1"| DM1["Diffusion Model Step"]
        TE["Text Embeddings"] --> DM1
        DM1 --> |"Iteration 2"| DM2["Diffusion Model Step"]
        DM2 --> |"..."| DM3["Diffusion Model Step"]
        DM3 --> |"Iteration N"| DMN["Diffusion Model Step"]
        DMN --> LR["Latent Representation"]
        LR --> VAE["VAE Decoder"]
        VAE --> V["Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:51-62]()

## 5. Video Enhancement

For generated videos (when `num_frames > 1`), the system can optionally apply video enhancement techniques to improve quality:

```mermaid
flowchart LR
    subgraph "Video Enhancement"
        direction TB
        RV["Raw Video"] --> VE["Video Enhancer"]
        P["Prompt"] --> VE
        GS["Guidance Scale"] --> VE
        FPS["FPS Setting"] --> VE
        S["Steps"] --> VE
        VE --> EV["Enhanced Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:63-66](), [opensora/serve/gradio_web_server.py:190-194]()

## 6. Output Handling

Generated outputs are processed differently based on whether they are single images (`num_frames=1`) or videos:

### 6.1 Image Output Processing

For single images, the system:
- Rearranges tensor dimensions to match image format
- Saves images with appropriate naming
- Creates image grids for multiple samples

Sources: [opensora/serve/gradio_web_server.py:66-89]()

### 6.2 Video Output Processing

For videos, the system:
- Saves individual video files for each sample
- Creates video grids for multiple samples
- Sets appropriate quality and FPS parameters

Sources: [opensora/serve/gradio_web_server.py:90-123]()

## 7. Web Interface

The inference system provides a Gradio web interface for easy interaction:

```mermaid
classDiagram
    class GradioBlocks {
        +Markdown components
        +Sliders for parameters
        +Text input for prompt
        +Video output
        +Examples section
    }
    
    class Parameters {
        +seed
        +randomize_seed
        +num_frames
        +num_samples
        +guidance_scale
        +inference_steps
    }
    
    class OutputHandler {
        +Process result
        +Display video
        +Return seed
    }
    
    GradioBlocks -- Parameters : contains
    GradioBlocks -- OutputHandler : uses
    Parameters -- "generate()" : inputs to
    "generate()" -- OutputHandler : outputs to
```

Sources: [opensora/serve/gradio_web_server.py:202-306]()

### 7.1 Interface Components

The web interface consists of:
- Parameter controls (sliders, checkboxes)
- Prompt input field
- Video output display
- Example prompts for demonstration

Sources: [opensora/serve/gradio_web_server.py:208-279]()

### 7.2 Example Prompts

The system includes a variety of example prompts in both English and Chinese to demonstrate the capabilities of the generation system. These examples cover a range of scenarios including animals, landscapes, fantasy scenes, and more.

Sources: [opensora/serve/gradio_utils.py:45-80]()

## 8. Command-Line Arguments

The inference system supports various command-line arguments for customization:

| Argument | Description | Default |
|----------|-------------|---------|
| --model_path | Path to the model | LanguageBind/Open-Sora-Plan-v1.0.0 |
| --version | Model version | v1_3 |
| --caption_refiner | Path to caption refiner model | None |
| --ae | Autoencoder type | CausalVAEModel_4x8x8 |
| --ae_path | Autoencoder path | CausalVAEModel_4x8x8 |
| --text_encoder_name_1 | Primary text encoder | DeepFloyd/t5-v1_1-xxl |
| --text_encoder_name_2 | Secondary text encoder | None |
| --save_img_path | Output directory | ./test_gradio |
| --fps | Output video FPS | 18 |
| --enable_tiling | Enable tiling for large resolutions | False |
| --enhance_video | Path to video enhancement model | None |

Sources: [opensora/serve/gradio_web_server.py:156-180]()

## 9. Usage Examples

### 9.1 Basic Usage

To generate a video from a text prompt:

1. Provide a text prompt describing the desired video
2. Set parameters such as number of frames, guidance scale, etc.
3. Run the generation process
4. View and save the output video

### 9.2 Advanced Usage

For advanced usage scenarios:

1. Enable prompt refinement for improved text interpretation
2. Apply video enhancement for higher quality outputs
3. Use specific random seeds for reproducible results
4. Generate multiple samples to select the best result

Sources: [opensora/serve/gradio_web_server.py:22-152]()

---

# Page: Text-to-Video Generation

# Text-to-Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/T2V.md](docs/T2V.md)
- [opensora/sample/caption_refiner.py](opensora/sample/caption_refiner.py)
- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)
- [scripts/causalvae/rec_image.sh](scripts/causalvae/rec_image.sh)
- [scripts/text_condition/gpu/sample_t2v_v1_3.sh](scripts/text_condition/gpu/sample_t2v_v1_3.sh)
- [scripts/text_condition/npu/train_t2v_v1_3.sh](scripts/text_condition/npu/train_t2v_v1_3.sh)

</details>



## Purpose and Scope

This document explains how to generate videos from text prompts using the Open-Sora-Plan system. It covers the end-to-end process of text-to-video generation, including prompt refinement, diffusion model generation, and configuring various generation parameters. For information about training text-to-video models, see [Text-to-Video Training](#5.1). For image-to-video generation, see [Image-to-Video Generation](#6.2).

## System Overview

The text-to-video generation system converts natural language descriptions into high-quality videos through a series of processing steps. The system combines state-of-the-art language models, diffusion models, and video compression techniques to generate temporally coherent and visually appealing videos.

```mermaid
flowchart TD
    subgraph "Text Processing"
        TP["Text Prompt"] --> PR["Prompt Refiner (Optional)"]
        PR --> FP["Formatted Prompt"]
        FP --> TE["Text Encoder (T5-XXL)"]
        TE --> TE_E["Text Embeddings"]
    end
    
    subgraph "Video Generation"
        TE_E --> DM["Diffusion Model"]
        DM --> LR["Latent Representation"]
        LR --> VAE["VAE Decoder (WFVAE)"]
        VAE --> OV["Output Video"]
    end
    
    subgraph "Post-Processing"
        OV --> EV["Video Enhancement (Optional)"]
        EV --> SV["Saved Video"]
    end
```

Sources: [opensora/serve/gradio_web_server.py:22-152](), [opensora/sample/caption_refiner.py:1-37]()

### Key Components

| Component | Description | Implementation |
|-----------|-------------|----------------|
| Prompt Refiner | Enhances input prompts with additional details to improve video quality | `OpenSoraCaptionRefiner` |
| Text Encoder | Converts text into embeddings that guide the diffusion process | T5-XXL model |
| Diffusion Model | Generates latent representations from text embeddings | Various versions (v1.0-v1.3) |
| VAE | Decodes latent representations into pixel space | WFVAE or CausalVideoVAE |
| Video Enhancer | Optional component for post-processing enhancement | VEnhancer |

Sources: [opensora/sample/caption_refiner.py:13-37](), [opensora/serve/gradio_web_server.py:188-200]()

## Generation Process

```mermaid
sequenceDiagram
    participant User
    participant PR as "Prompt Refiner"
    participant P as "Pipeline"
    participant DM as "Diffusion Model"
    participant VAE as "VAE Decoder"
    participant EV as "Video Enhancer"
    participant FS as "File System"
    
    User->>+P: generate(prompt, parameters)
    opt If caption refiner is enabled
        P->>PR: get_refiner_output(prompt)
        PR-->>P: refined_prompt
    end
    
    P->>P: Apply template formatting
    P->>+DM: Generate latent representation
    DM-->>-P: latent_videos
    
    P->>+VAE: Decode latents
    VAE-->>-P: pixel_videos
    
    opt If video enhancement is enabled
        P->>+EV: enhance_a_video(videos, prompt, params)
        EV-->>-P: enhanced_videos
    end
    
    P->>FS: Save video
    P-->>-User: Return video path
```

Sources: [opensora/serve/gradio_web_server.py:22-152](), [opensora/sample/caption_refiner.py:24-37]()

### Step 1: Text Prompt Processing

The system first processes the input text prompt:

1. The raw prompt can optionally be refined using the `OpenSoraCaptionRefiner` which adds details about subject, action, scene, and camera language
2. The refined prompt is then formatted with a template that adds aesthetic quality keywords
3. A negative prompt is also provided to discourage unwanted elements in the output

```
Positive template: "high quality, high aesthetic, {user_prompt}"
Negative template: "nsfw, lowres, bad anatomy, bad hands, text, error..." (and other unwanted elements)
```

Sources: [opensora/serve/gradio_utils.py:10-17](), [opensora/sample/caption_refiner.py:7-11]()

### Step 2: Diffusion Model Generation

The diffusion model generates the video in latent space:

1. The formatted prompt is encoded by the text encoder (T5-XXL)
2. The diffusion model generates a latent representation guided by the text embeddings
3. Key parameters like `guidance_scale` and `num_inference_steps` control this process

The diffusion process can use different sampling methods, with `EulerAncestralDiscrete` being the recommended default.

Sources: [opensora/serve/gradio_web_server.py:44-62](), [scripts/text_condition/gpu/sample_t2v_v1_3.sh:1-23]()

### Step 3: VAE Decoding

The latent representation is decoded to pixel space:

1. The Variational Autoencoder (either WFVAE or CausalVideoVAE) decodes the latent representation
2. The VAE transforms the abstract latent space into visual pixel data
3. This produces the raw video output before any enhancements

Sources: [scripts/causalvae/rec_image.sh:1-7](), [opensora/serve/gradio_web_server.py:63-90]()

### Step 4: Post-Processing

Optional post-processing steps can be applied:

1. Video enhancement using the `VEnhancer` model if specified
2. For multiple samples, a video grid is created
3. The final output is saved in the specified format (MP4 for videos, JPEG for image sequences)

Sources: [opensora/serve/gradio_web_server.py:63-123](), [opensora/serve/gradio_web_server.py:190-194]()

## Configuration Parameters

The generation process can be customized with various parameters:

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `prompt` | The text description of the desired video | N/A | More detailed prompts generally produce better results |
| `seed` | Random seed for reproducibility | 0 | Can be randomized per generation |
| `num_frames` | Number of frames to generate | 29 | Higher values create longer videos (29, 61, 93 supported) |
| `num_samples` | Number of video samples to generate | 1 | Creates multiple variations from the same prompt |
| `guidance_scale` | Controls how closely the model follows the prompt | 7.5 | Higher values follow the prompt more closely |
| `num_inference_steps` | Number of denoising steps | 50-100 | More steps = higher quality but slower generation |
| `height` | Video height | 352 | Common resolutions: 352×640, 480×640 |
| `width` | Video width | 640 | Resolution is model-dependent |
| `fps` | Frames per second for the output video | 18 | Controls playback speed |
| `sample_method` | Diffusion sampling algorithm | EulerAncestralDiscrete | Affects quality and generation characteristics |

Sources: [opensora/serve/gradio_web_server.py:22-32](), [scripts/text_condition/gpu/sample_t2v_v1_3.sh:1-23]()

## Using the Generation System

There are two primary interfaces for video generation: the command-line and the web interface.

### Command-Line Interface

The command-line interface provides the most flexibility for video generation:

```bash
# Basic usage on a single GPU
CUDA_VISIBLE_DEVICES=0 torchrun --nnodes=1 --nproc_per_node 1 \
    -m opensora.sample.sample \
    --model_path /path/to/model \
    --version v1_3 \
    --num_frames 93 \
    --height 352 \
    --width 640 \
    --text_encoder_name_1 "/path/to/mt5-xxl" \
    --text_prompt "examples/prompts.txt" \
    --ae WFVAEModel_D8_4x8x8 \
    --ae_path "/path/to/vae" \
    --save_img_path "./output" \
    --fps 18 \
    --guidance_scale 7.5 \
    --num_sampling_steps 100 \
    --sample_method EulerAncestralDiscrete
```

For faster generation on multiple GPUs with sequence parallelism:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 torchrun --nnodes=1 --nproc_per_node 8 \
    -m opensora.sample.sample \
    # [same parameters as above] \
    --sp  # Enable sequence parallelism
```

Sources: [scripts/text_condition/gpu/sample_t2v_v1_3.sh:1-23](), [docs/T2V.md:124-156]()

### Web Interface

The system also provides a Gradio web interface for interactive video generation:

```bash
python -m opensora.serve.gradio_web_server \
    --model_path /path/to/model \
    --version v1_3 \
    --ae WFVAEModel_D8_4x8x8 \
    --ae_path /path/to/vae \
    --text_encoder_name_1 /path/to/mt5-xxl \
    --caption_refiner /path/to/refiner \  # Optional
    --save_img_path ./output \
    --gradio_port 11900
```

The web interface provides sliders for parameters like seed, number of frames, samples, guidance scale, and inference steps, making it easy to experiment with different settings.

Sources: [opensora/serve/gradio_web_server.py:201-306]()

## Example Prompts

The system comes with a variety of example prompts that demonstrate its capabilities:

```mermaid
graph TD
    subgraph "Example Text-to-Video Topics"
        Animals["Animals (pandas, chameleons, otters)"]
        Scenery["Scenic Views (coastlines, architecture)"]
        Characters["Character Studies (people, monsters)"]
        Fantasy["Fantasy Scenes (magical forests, creatures)"]
        Food["Food (burgers, culinary shots)"]
        Art["Artistic Styles (animations, portraits)"]
    end
```

Example prompt: "A 3D animation depicts a small, round, fluffy creature with big, expressive eyes exploring a vibrant, enchanted forest. This whimsical creature, a blend of a rabbit and a squirrel, has soft blue fur and a bushy, striped tail..."

Sources: [opensora/serve/gradio_utils.py:45-80]()

## Performance Considerations

The generation process can be resource-intensive. Here are some optimization considerations:

1. **Single GPU vs. Multi-GPU**:
   - For a single video: Use a single GPU for smaller frame counts/resolutions
   - For faster generation: Use sequence parallelism across multiple GPUs
   - For batch generation: Process multiple prompts in parallel on separate GPUs

2. **Memory Requirements**:
   - Higher resolutions and frame counts require more VRAM
   - The `--enable_tiling` option can reduce memory usage by processing in tiles

3. **Generation Speed Trade-offs**:
   - Reducing `num_inference_steps` speeds up generation but may reduce quality
   - Lower resolution and frame count generations are faster
   - The choice of sampling method affects both speed and quality

Sources: [docs/T2V.md:124-156](), [opensora/serve/gradio_web_server.py:166-168]()

## Troubleshooting

| Issue | Possible Solution |
|-------|------------------|
| Out of memory errors | Reduce frame count, resolution, or use `--enable_tiling` |
| Poor quality output | Increase guidance scale, use more inference steps, or refine prompt |
| Inconsistent videos | Use a fixed seed for reproducibility |
| Slow generation | Use sequence parallelism or reduce parameters |
| Models not loading | Verify paths to model, VAE, and text encoder are correct |

Sources: [docs/T2V.md:124-156](), [opensora/serve/gradio_web_server.py:15-21]()

---

# Page: Image-to-Video Generation

# Image-to-Video Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)

</details>



This page documents the Image-to-Video generation system in Open-Sora-Plan. This system takes one or more input images and generates a complete video through a specialized diffusion-based inpainting approach. For information about generating videos from text prompts, see [Text-to-Video Generation](#6.1).

## Overview and Capabilities

The Image-to-Video generation system in Open-Sora-Plan v1.3 allows for generating videos conditioned on input images through several modes:

- **Single Image to Video (I2V)**: Generate a complete video starting from a single image
- **Transition**: Generate a smooth video transitioning between two images
- **Continuation**: Generate additional frames to continue an existing video sequence
- **Random Frame Inpainting**: Fill in randomly masked frames of a video

```mermaid
flowchart LR
    subgraph "Input"
        II["Input Image(s)"]
        TP["Text Prompt"]
    end

    subgraph "Mask Generation"
        MP["MaskProcessor"]
        MC["MaskCompressor"]
        NA["Noise Adder"]
    end

    subgraph "Diffusion Process"
        VAE_E["VAE Encoder"]
        DM["Diffusion Model"]
        VAE_D["VAE Decoder"]
    end

    II --> MP
    MP --> |"Masked Pixel Values"| NA
    MP --> |"Mask"| MC
    NA --> |"Noised Masked Pixel Values"| VAE_E
    MC --> |"Compressed Mask"| DM
    TP --> |"Prompt Embeddings"| DM
    VAE_E --> |"Latent Representation"| DM
    DM --> |"Generated Latents"| VAE_D
    VAE_D --> |"Generated Video"| OUT["Output Video"]
```

Sources: [opensora/sample/pipeline_inpaint.py:87-615](), [opensora/utils/mask_utils.py:120-167]()

## Core Components

### Inpainting Pipeline

The Image-to-Video generation is implemented through the `OpenSoraInpaintPipeline` class, which extends the base `OpenSoraPipeline` with additional functionality for handling image conditions and mask generation.

```mermaid
classDiagram
    class OpenSoraPipeline {
        +vae
        +text_encoder
        +tokenizer
        +transformer
        +scheduler
        +encode_prompt()
        +prepare_latents()
        +decode_latents()
    }
    
    class OpenSoraInpaintPipeline {
        +mask_processor
        +mask_compressor
        +noise_adder
        +check_inputs()
        +get_resize_transform()
        +get_video_transform()
        +get_mask_type_cond_indices()
        +get_masked_pixel_values_mask()
        +__call__()
    }
    
    class MaskProcessor {
        +mask_generators
        +get_mask()
        +__call__()
    }
    
    class MaskCompressor {
        +ae_stride_t
        +ae_stride_h
        +ae_stride_w
        +__call__()
    }
    
    class GaussianNoiseAdder {
        +mean
        +std
        +clear_ratio
        +add_noise()
    }
    
    OpenSoraPipeline <|-- OpenSoraInpaintPipeline
    OpenSoraInpaintPipeline --> MaskProcessor : uses
    OpenSoraInpaintPipeline --> MaskCompressor : uses
    OpenSoraInpaintPipeline --> GaussianNoiseAdder : may use
```

Sources: [opensora/sample/pipeline_inpaint.py:87-108]()

### Mask Types and Processing

The system supports various mask types, each implementing a different approach to image-to-video generation:

| Mask Type | Description | Implementation |
|-----------|-------------|----------------|
| `t2iv` | All frames are masked (text-to-video mode) | `T2IVMaskGenerator` |
| `i2v` | First frame retained, all others masked | `I2VMaskGenerator` |
| `transition` | First and last frames retained, middle frames masked | `TransitionMaskGenerator` |
| `continuation` | First N frames retained, remaining frames masked | `ContinuationMaskGenerator` |
| `clear` | No masking, all frames visible | `ClearMaskGenerator` |
| `random_temporal` | Random frames are masked | `RandomTemporalMaskGenerator` |

The `MaskProcessor` class orchestrates the creation of appropriate masks based on the specified mask type:

```mermaid
flowchart TD
    MaskType["MaskType Enum"] --> MP["MaskProcessor"]
    
    subgraph "Mask Generators"
        T2IV["T2IVMaskGenerator"]
        I2V["I2VMaskGenerator"]
        TR["TransitionMaskGenerator"]
        CO["ContinuationMaskGenerator"]
        CL["ClearMaskGenerator"]
        RT["RandomTemporalMaskGenerator"]
    end
    
    MP --> T2IV
    MP --> I2V
    MP --> TR
    MP --> CO
    MP --> CL
    MP --> RT
    
    MP --> |"Creates Mask"| OUT["Mask (B,C,T,H,W)"]
    MP --> |"Creates Masked Pixel Values"| MPIX["Masked Pixel Values (B,C,T,H,W)"]
```

Sources: [opensora/utils/mask_utils.py:20-166]()

### Gaussian Noise Addition for Motion Enhancement

The `GaussianNoiseAdder` class can add controlled noise to the masked pixel values, which helps promote more dynamic motion in the generated videos:

```python
# Configuration of noise strength when calling the pipeline
noise_strength = 0.0  # Value between 0.0 and 1.0
```

The noise is applied only to masked regions, with the noise level controlled by a log-normal distribution based on the provided noise strength.

Sources: [opensora/utils/mask_utils.py:195-219](), [opensora/sample/pipeline_inpaint.py:424-425]()

## Workflow and Execution

### Input Processing

The pipeline accepts input images or video frames, which are resized and transformed to match the required dimensions:

```mermaid
flowchart LR
    subgraph "Input Types"
        IMG["Image File(s)"] --> Loader
        VID["Video File"] --> Loader
    end
    
    Loader --> |"load pixels"| PV["Pixel Values"]
    PV --> RT["Resize Transform"]
    RT --> |"resized pixels"| VT["Video Transform"]
    VT --> |"normalized pixels"| PP["Processed Pixels"]
```

Sources: [opensora/sample/pipeline_inpaint.py:44-76](), [opensora/sample/pipeline_inpaint.py:181-211]()

### Mask Generation and Conditioning

Based on the selected mask type and input, the system generates appropriate masks and prepares the conditioning:

```mermaid
flowchart TD
    II["Input Images/Video"] --> MT["Determine Mask Type"]
    MT --> MP["MaskProcessor"]
    MP --> |"Apply Mask"| M["Mask (1=masked, 0=visible)"]
    MP --> |"Masked Pixels"| MPV["Masked Pixel Values"]
    
    M --> |"Compress"| MC["MaskCompressor"]
    MPV --> |"Optional"| NA["Gaussian Noise Adder"]
    
    NA --> VAE["VAE Encoder"]
    VAE --> LR["Latent Representation"]
    
    MC --> CM["Compressed Mask"]
    
    LR --> |"Input to"| DM["Diffusion Model"]
    CM --> |"Input to"| DM
```

Sources: [opensora/sample/pipeline_inpaint.py:237-290](), [opensora/utils/mask_utils.py:145-167]()

### Diffusion Process and Output Generation

The diffusion process uses both the text prompt and image conditions to generate the video:

```mermaid
flowchart TD
    TP["Text Prompt"] --> TE["Text Encoder"]
    TE --> PE["Prompt Embeddings"]
    
    LR["Latent Representation"] --> |"Concat with Mask"| LRM["Latent + Mask"]
    LRM --> DM["Diffusion Model"]
    PE --> DM
    
    DM --> |"Denoised Latents"| VDEC["VAE Decoder"]
    VDEC --> OV["Output Video"]
```

Sources: [opensora/sample/pipeline_inpaint.py:515-602]()

## Technical Implementation Details

### Progressive Training Strategy

The image-to-video diffusion model is trained progressively with different mask types to help it learn tasks of increasing difficulty:

1. **Initial stages**: Heavy retention of frames (≥50%) with simpler tasks 
2. **Middle stages**: Reduced frame retention (≥25%, then ≥12.5%) with same task mix
3. **Later stages**: Focus shifts to more complex tasks (i2v, transition)
4. **Final stages**: High quality data with complex task mix

This progressive approach enables the model to first develop basic capabilities for frame inpainting before tackling more challenging video generation tasks.

Sources: [docs/Report-v1.3.0.md:405-427]()

### Conditional Image Noise Injection

Adding controlled noise to conditional images enhances the model's ability to generate more dynamic motion:

```mermaid
flowchart LR
    II["Input Image"] --> CP["Conditional Pixels"]
    CP --> |"Masked Areas = 0"| MP["Masked Pixels"]
    
    RNG["Random Noise Generator"] --> |"noise_sigma ~ exp(Normal(mean, std))"| NS["Noise Strength"]
    NS --> |"Scale"| RN["Random Noise"]
    
    MP --> |"Add in Masked Areas"| NMP["Noised Masked Pixels"]
    RN --> |"Applied only to masked areas"| NMP
    
    NMP --> DM["Diffusion Model"]
```

The noise strength parameter (0.0-1.0) controls the amount of noise added, with 0.0 meaning no noise and higher values producing more dynamic but potentially less controlled motion.

Sources: [opensora/utils/mask_utils.py:205-219](), [docs/Report-v1.3.0.md:434-437]()

## Usage and Parameters

The image-to-video generation can be invoked through the command line with the following key parameters:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `--model_type` | Set to "inpaint" or "i2v" for image-to-video | `inpaint` |
| `--conditional_pixel_values_path` | Path to input image(s) | `examples/cond_pix_path.txt` |
| `--mask_type` | Type of mask to use | `i2v`, `transition` |
| `--num_frames` | Number of frames to generate | `93` |
| `--height` | Output video height | `352` |
| `--width` | Output video width | `640` |
| `--max_hxw` | Maximum height×width product | `236544` |
| `--noise_strength` | Strength of noise added to enhance motion | `0.0` to `1.0` |
| `--crop_for_hw` | Use fixed dimensions | (flag) |
| `--fps` | Frames per second in output | `18` |

Example script usage:

```bash
torchrun --nproc_per_node 8 --master_port 29513 \
    -m opensora.sample.sample \
    --model_type "inpaint" \
    --model_path model_path \
    --version v1_3 \
    --num_frames 93 \
    --height 352 \
    --width 640 \
    --max_hxw 236544 \
    --crop_for_hw \
    --text_prompt examples/cond_prompt.txt \
    --conditional_pixel_values_path examples/cond_pix_path.txt \
    --ae WFVAEModel_D8_4x8x8 \
    --ae_path "/path/to/latent8" \
    --noise_strength 0.0
```

Sources: [scripts/text_condition/gpu/sample_inpaint_v1_3.sh:1-28](), [opensora/utils/sample_utils.py:266-285]()

## Limitations and Considerations

- Very short input prompts may benefit from using the Prompt Refiner (documented in section [3.3](#3.3))
- The Image-to-Video model does not use a semantic adapter in v1.3, as experiments showed dataset quality had more impact than adapter architecture
- Higher `noise_strength` values produce more dynamic motion but may reduce control over the output
- The model achieves best results with complementary text prompts that describe the intended motion

Sources: [docs/Report-v1.3.0.md:428-432]()

---

# Page: Video Enhancement

# Video Enhancement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/models/frame_interpolation/interpolation.py](opensora/models/frame_interpolation/interpolation.py)
- [opensora/models/super_resolution/README.md](opensora/models/super_resolution/README.md)
- [opensora/models/super_resolution/basicsr/data/__init__.py](opensora/models/super_resolution/basicsr/data/__init__.py)
- [opensora/models/super_resolution/basicsr/models/sr_model.py](opensora/models/super_resolution/basicsr/models/sr_model.py)
- [opensora/models/super_resolution/basicsr/test_img.py](opensora/models/super_resolution/basicsr/test_img.py)
- [opensora/models/super_resolution/basicsr/utils/options.py](opensora/models/super_resolution/basicsr/utils/options.py)
- [opensora/models/super_resolution/options/test/test_single_config.yml](opensora/models/super_resolution/options/test/test_single_config.yml)
- [opensora/models/super_resolution/run.py](opensora/models/super_resolution/run.py)

</details>



Video Enhancement in Open-Sora-Plan provides techniques to improve the quality of generated videos through super resolution (increasing spatial resolution) and frame interpolation (increasing temporal resolution). These post-processing methods can be applied to any video output from the Open-Sora-Plan system to enhance visual fidelity and smoothness.

For information about generating initial videos, see [Text-to-Video Generation](#6.1) and [Image-to-Video Generation](#6.2).

## Overview

The Video Enhancement system consists of two primary components:

```mermaid
flowchart TD
    subgraph "Video Enhancement"
        SR["Super Resolution (RGT Model)"]
        FI["Frame Interpolation (AMT-G Model)"]
    end
    
    Input["Generated Video\nLow Resolution/Low FPS"] --> SR
    Input --> FI
    SR --> Output1["Higher Resolution Video"]
    FI --> Output2["Higher FPS Video"]
    
    SR --> Combined
    FI --> Combined
    Combined["Combined Enhancement\n(Apply Both)"] --> FinalOutput["Final Enhanced Video\nHigh Resolution/High FPS"]
```

Sources: [opensora/models/super_resolution/run.py](), [opensora/models/frame_interpolation/interpolation.py]()

The enhancement process can be applied in either order or independently, depending on the specific quality improvements needed.

## Super Resolution

Super resolution upscales video resolution using the RGT (Residual Group Transformer) model to improve spatial detail. The system supports 2x and 4x upscaling factors.

### Super Resolution Process Flow

```mermaid
flowchart TD
    subgraph "video_sr function"
        VInput["Input Video"] --> Split["Extract Video Frames"]
        Split --> FrameProc["Process Individual Frames\nvia Multi-threading"]
        FrameProc --> TempStorage["Store in Temporary Folders\ntemp_LR/temp_HR"]
        TempStorage --> SRProc["Apply Super Resolution\nvia image_sr"]
        SRProc --> RecVideo["Reconstruct Video\nfrom Enhanced Frames"]
        RecVideo --> CleanUp["Clean Up Temporary Files"]
    end
    
    subgraph "image_sr function"
        DataLoad["Load Frame Dataset"] --> ModelInit["Initialize RGT Model"]
        ModelInit --> Apply["Apply SR to Each Frame"]
        Apply --> SaveResult["Save Enhanced Frames"]
    end
    
    FrameProc -- "Low-res frames" --> DataLoad
    SRProc -- "Calls" --> DataLoad
```

Sources: [opensora/models/super_resolution/run.py:60-123](), [opensora/models/super_resolution/basicsr/test_img.py:10-42]()

### Implementation Details

The super resolution component uses a multi-stage approach:

1. **Frame Extraction**: The input video is split into individual frames
2. **Pre-processing**: Each frame is processed in parallel using multi-threading
3. **Super Resolution Application**: The RGT model upscales each frame
4. **Video Reconstruction**: Enhanced frames are combined back into a video

#### Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `SR` | Upscaling factor | `'x4'` | Options: `'x2'` or `'x4'` |
| `ckpt_path` | Path to model checkpoint | - | Path to the RGT model weights |
| `root_path` | Root directory | - | Base directory for the RGT project |
| `input_dir` | Input video path | - | Path to the video to enhance |
| `output_dir` | Output directory | - | Where to save the enhanced video |
| `mul_numwork` | Number of worker threads | `16` | For parallel frame processing |
| `use_chop` | Use chunking for large images | `True` | Saves memory for large frames |

Sources: [opensora/models/super_resolution/run.py:125-137]()

#### Performance Considerations

Memory usage scales with the resolution of the input frames:
- A 256×256 frame requires approximately 3GB of VRAM and takes about 1 second per frame on an NVIDIA 4090
- A 512×512 frame requires approximately 19GB of VRAM and takes about 5 seconds per frame on an NVIDIA 4090

Using `use_chop=True` reduces memory requirements but may affect quality or performance.

Sources: [opensora/models/super_resolution/README.md:18-24]()

## Frame Interpolation

Frame interpolation increases the frame rate of videos by generating intermediate frames between existing ones. The system uses the AMT-G (Adaptive Multi-scale Transformer with Guided Flow) model.

### Frame Interpolation Process Flow

```mermaid
flowchart TD
    subgraph "Frame Interpolation Pipeline"
        Input["Input Video"] --> GetInput["get_input_video_from_path\nExtract frames & scale if needed"]
        GetInput --> LoadModel["load_model\nInitialize AMT-G model"]
        LoadModel --> Interpolate["interpolater\nGenerate intermediate frames"]
        Interpolate --> WriteOut["write\nCombine frames into video"]
    end
    
    subgraph "interpolater function"
        InFrames["Input Frames"] --> I1["Iteration 1\nDouble frame count"]
        I1 --> I2["Iteration 2 (optional)\nDouble frame count again"]
        I2 --> I3["Further iterations\nbased on 'iters' parameter"]
        I3 --> OutFrames["Output Frames\n2^iters × more frames"]
    end
    
    GetInput -- "Input frames" --> InFrames
    OutFrames -- "Enhanced frames" --> WriteOut
```

Sources: [opensora/models/frame_interpolation/interpolation.py:118-148](), [opensora/models/frame_interpolation/interpolation.py:150-174]()

### Implementation Details

The frame interpolation process consists of several steps:

1. **Input Processing**: The video is loaded and frames are extracted
2. **VRAM Adaptation**: If necessary, frames are scaled down to fit within available VRAM
3. **Model Initialization**: The AMT-G model is loaded with pre-trained weights
4. **Iterative Interpolation**: For each iteration, intermediate frames are created between each pair of existing frames
5. **Output Generation**: All frames (original + generated) are combined into the final video

Each iteration doubles the number of frames, so with `iters=2`, a 30fps video would become a 120fps video (30 → 60 → 120).

#### Configuration Parameters

| Parameter | Description | Default | Notes |
|-----------|-------------|---------|-------|
| `ckpt` | Path to model checkpoint | `'amt-g.pth'` | Path to the AMT-G model weights |
| `niters` | Number of interpolation iterations | `1` | Each iteration doubles the frame count |
| `input` | Input video path | `'test.mp4'` | Path to the video to enhance |
| `output_path` | Output directory | `'results'` | Where to save the enhanced video |
| `frame_rate` | Output frame rate | `30` | FPS of the output video |

Sources: [opensora/models/frame_interpolation/interpolation.py:178-193]()

#### Memory Management

The system automatically scales input frames if they would exceed available VRAM:

```python
scale = anchor_resolution / (h * w) * np.sqrt((vram_avail - anchor_memory_bias) / anchor_memory)
scale = 1 if scale > 1 else scale
scale = 1 / np.floor(1 / np.sqrt(scale) * 16) * 16
```

This dynamic scaling ensures the model can run on GPUs with varying memory capacities.

Sources: [opensora/models/frame_interpolation/interpolation.py:80-83]()

## Integration with Open-Sora-Plan

The video enhancement components are designed to work as post-processing steps after video generation. The typical workflow is:

```mermaid
flowchart LR
    subgraph "Open-Sora Generation"
        T2V["Text-to-Video Generation"] --> GenVideo["Generated Video"]
        I2V["Image-to-Video Generation"] --> GenVideo
    end
    
    subgraph "Video Enhancement"
        SR["Super Resolution\nvideo_sr()"]
        FI["Frame Interpolation\ninterpolater()"]
    end
    
    GenVideo --> SR
    GenVideo --> FI
    SR --> EnhancedSR["Resolution-Enhanced Video"]
    FI --> EnhancedFI["Frame-Rate-Enhanced Video"]
    
    EnhancedSR --> BothEnhanced["Fully Enhanced Video"]
    EnhancedFI --> BothEnhanced
```

To apply both enhancements, you can process the video in either order:
1. Apply frame interpolation first, then super resolution
2. Apply super resolution first, then frame interpolation

The optimal order may depend on your specific use case and available computational resources.

## Usage Examples

### Super Resolution

```python
# Command line usage
python run.py --SR x4 --root_path /path_to_RGT --input_dir /path/to/input/video.mp4 --output_dir /path/to/output

# For better quality when memory allows
python run.py --SR x4 --use_chop False --input_dir /path/to/input/video.mp4 --output_dir /path/to/output
```

Sources: [opensora/models/super_resolution/run.py:138-138](), [opensora/models/super_resolution/README.md:11-18]()

### Frame Interpolation

```python
# Command line usage
python interpolation.py --ckpt amt-g.pth --niters 2 --input /path/to/input/video.mp4 --output_path /path/to/output --frame_rate 60
```

Sources: [opensora/models/frame_interpolation/interpolation.py:194-197]()

---

# Page: Deployment

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/LICENSE](docker/LICENSE)
- [docker/README.md](docker/README.md)
- [docker/build_docker.png](docker/build_docker.png)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/dockerfile.base](docker/dockerfile.base)
- [docker/packages.txt](docker/packages.txt)
- [docker/ports.txt](docker/ports.txt)
- [docker/postinstallscript.sh](docker/postinstallscript.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/run_docker.png](docker/run_docker.png)
- [docker/setup_env.sh](docker/setup_env.sh)
- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)

</details>



This document describes the options for deploying and using the Open-Sora-Plan models. It covers two primary deployment methods: the Gradio web interface for interactive video generation, and the Docker environment for containerized deployment. For information about the inference system and generation processes themselves, see [Inference System](#6).

## Overview of Deployment Options

Open-Sora-Plan supports two main deployment approaches, each suitable for different use cases:

```mermaid
flowchart TD
    subgraph "Deployment Options"
        GradioWeb["Gradio Web Interface"]
        DockerEnv["Docker Environment"]
    end
    
    subgraph "Model Components"
        diffModel["OpenSoraDiffusionModel"]
        vaeModel["WFVAEModel"]
        promptRefiner["OpenSoraCaptionRefiner"]
        videoEnhancer["VEnhancer"]
    end
    
    subgraph "User Interaction"
        webBrowser["Web Browser"]
        commandLine["Command Line"]
    end
    
    GradioWeb --> diffModel
    GradioWeb --> vaeModel
    GradioWeb --> promptRefiner
    GradioWeb --> videoEnhancer
    
    DockerEnv --> GradioWeb
    DockerEnv --> commandLine
    
    webBrowser --> GradioWeb
    commandLine --> DockerEnv
```

Sources: 
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)
- [docker/README.md](docker/README.md)

## Gradio Web Interface

The Gradio web interface provides an interactive way to generate videos from text prompts. It allows users to configure generation parameters through a user-friendly UI.

### Architecture

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        UI["Web UI Components"]
        GenFunction["generate() Function"]
        ArgParser["Command Line Arguments"]
        Pipeline["Pipeline Preparation"]
    end
    
    subgraph "Model Initialization"
        PrepPipeline["prepare_pipeline()"]
        CaptionRef["OpenSoraCaptionRefiner"]
        VidEnhance["VEnhancer (optional)"]
    end
    
    subgraph "Generation Process"
        TextPrompt["Text Prompt Processing"]
        DiffusionRun["Pipeline Execution"]
        VideoSave["Video Saving"]
    end
    
    User["User"] --> UI
    UI --> GenFunction
    ArgParser --> Pipeline
    Pipeline --> PrepPipeline
    ArgParser --> CaptionRef
    ArgParser --> VidEnhance
    
    GenFunction --> TextPrompt
    TextPrompt --> CaptionRef
    TextPrompt --> DiffusionRun
    DiffusionRun --> VidEnhance
    DiffusionRun --> VideoSave
    VideoSave --> UI
```

Sources:
- [opensora/serve/gradio_web_server.py:21-152](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_utils.py:10-17](opensora/serve/gradio_utils.py)

### Setup and Configuration

To launch the Gradio web server, you need to run the `gradio_web_server.py` script with appropriate arguments. Below are the key configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the pre-trained model | `LanguageBind/Open-Sora-Plan-v1.0.0` |
| `--version` | Model version | `v1_3` |
| `--caption_refiner` | Path to the caption refiner model | `None` |
| `--ae` | VAE model type | `CausalVAEModel_4x8x8` |
| `--ae_path` | Path to the VAE model | `CausalVAEModel_4x8x8` |
| `--enhance_video` | Path to video enhancement model | `None` |
| `--enable_tiling` | Enable tiling for large resolutions | `False` |
| `--save_memory` | Enable memory optimization | `False` |
| `--gradio_port` | Port for the Gradio server | `11900` |
| `--fps` | Frames per second for output videos | `18` |

Sources:
- [opensora/serve/gradio_web_server.py:156-177](opensora/serve/gradio_web_server.py)

### Running the Web Interface

To start the Gradio web server with default settings:

```bash
python opensora/serve/gradio_web_server.py
```

For a more customized setup:

```bash
python opensora/serve/gradio_web_server.py \
    --model_path /path/to/model \
    --version v1_3 \
    --caption_refiner /path/to/refiner \
    --gradio_port 12000 \
    --fps 24 \
    --enable_tiling
```

The web interface will be accessible at `http://localhost:<gradio_port>`, where you can:

1. Enter a text prompt
2. Adjust generation parameters (frames, samples, guidance scale, steps)
3. Click "Run" to generate videos
4. View the generated video in the result panel

Sources:
- [opensora/serve/gradio_web_server.py:302-306](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_web_server.py:202-297](opensora/serve/gradio_web_server.py)

### User Interface Components

The Gradio interface comprises several input components for controlling generation:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        Logo["Logo & Title"]
        InputSection["Input Section"]
        ResultSection["Result Section"]
        ExamplesSection["Examples Section"]
    end
    
    subgraph "Input Controls"
        Prompt["Text Prompt Input"]
        Seeds["Seed & Randomize"]
        Frames["Number of Frames"]
        Samples["Number of Samples"]
        Guidance["Guidance Scale"]
        Steps["Inference Steps"]
        RunButton["Run Button"]
    end
    
    InputSection --> Prompt
    InputSection --> Seeds
    InputSection --> Frames
    InputSection --> Samples
    InputSection --> Guidance
    InputSection --> Steps
    InputSection --> RunButton
    
    RunButton --> Generate["generate() Function"]
    Generate --> ResultSection["Video Result Display"]
    ExamplesSection --> Prompt
```

Sources:
- [opensora/serve/gradio_web_server.py:202-277](opensora/serve/gradio_web_server.py)
- [opensora/serve/gradio_utils.py:28-43](opensora/serve/gradio_utils.py)

## Docker Environment

The Docker environment provides a containerized solution for both development and deployment. It includes all necessary dependencies and can be used to run the Gradio web interface or for command-line inference.

### Docker Architecture

```mermaid
flowchart TD
    subgraph "Docker Environment"
        Base["Base Image (NVIDIA PyTorch)"]
        Dependencies["Python & System Dependencies"]
        WorkDir["Workspace Mount"]
        Ports["Exposed Ports"]
    end
    
    subgraph "Build Process"
        DockerBuild["docker_build.sh"]
        BuildArgs["Build Arguments"]
        Dockerfile["dockerfile.base"]
    end
    
    subgraph "Run Process"
        DockerRun["docker_run.sh"]
        GPUAccess["GPU Access"]
        VolumeMounts["Volume Mounts"]
        PortExpose["Port Exposure"]
    end
    
    subgraph "Configuration Files"
        SetupEnv["setup_env.sh"]
        Requirements["requirements.txt"]
        Packages["packages.txt"]
        PortsFile["ports.txt"]
    end
    
    DockerBuild --> Dockerfile
    BuildArgs --> DockerBuild
    SetupEnv --> BuildArgs
    Requirements --> Dockerfile
    Packages --> Dockerfile
    
    DockerRun --> GPUAccess
    DockerRun --> VolumeMounts
    DockerRun --> PortExpose
    PortsFile --> PortExpose
    SetupEnv --> DockerRun
    
    Base --> Dockerfile
    Dockerfile --> Dependencies
    Dependencies --> WorkDir
    Ports --> DockerRun
```

Sources:
- [docker/dockerfile.base](docker/dockerfile.base)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/setup_env.sh](docker/setup_env.sh)

### Building the Docker Image

To build the Docker image for Open-Sora-Plan:

1. Navigate to the docker directory
2. Run the build script:

```bash
cd docker
./docker_build.sh
```

The build script uses the following key files:

- `setup_env.sh`: Defines environment variables like image tag and base image
- `dockerfile.base`: The main Dockerfile that sets up the environment
- `requirements.txt`: Lists Python dependencies
- `packages.txt`: Lists system packages to install

You can customize the Docker image by modifying:

- The `TAG` variable in `setup_env.sh` (default: `open_sora_plan:dev`)
- The `BASE_TAG` variable (default: `nvcr.io/nvidia/pytorch:23.05-py3`)
- Python dependencies in `requirements.txt`
- System packages in `packages.txt`

Sources:
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/setup_env.sh](docker/setup_env.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/packages.txt](docker/packages.txt)

### Running the Docker Container

To run the Docker container:

```bash
cd docker
./docker_run.sh
```

This script:

1. Checks if a container with the specified image is already running
2. If not, starts a new container with:
   - GPU access enabled (`--gpus all`)
   - The current directory mounted to `/home/developer/workspace`
   - Ports exposed as defined in `ports.txt`
3. Connects to the container's shell

Once inside the container, you can run the Gradio web server:

```bash
cd /path/to/open-sora-plan
python opensora/serve/gradio_web_server.py
```

Sources:
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/ports.txt](docker/ports.txt)

### Docker Configuration Options

The Docker environment can be customized through several configuration files:

| File | Purpose | Example Content |
|------|---------|-----------------|
| `setup_env.sh` | Environment variables | Docker tags, user settings |
| `requirements.txt` | Python dependencies | PyTorch, transformers, etc. |
| `packages.txt` | System packages | wget, curl, git |
| `ports.txt` | Exposed ports | `-p 6006:6006` |
| `postinstallscript.sh` | Custom setup scripts | Additional installation steps |

To expose the Gradio web interface from within Docker, ensure that the Gradio port (default: 11900) is added to `ports.txt`:

```
-p 11900:11900
```

Sources:
- [docker/setup_env.sh](docker/setup_env.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/packages.txt](docker/packages.txt)
- [docker/ports.txt](docker/ports.txt)
- [docker/postinstallscript.sh](docker/postinstallscript.sh)

## Deployment Workflow Comparison

The following table compares the two deployment options:

| Feature | Gradio Web Interface | Docker Environment |
|---------|----------------------|---------------------|
| **Use Case** | Interactive video generation | Development and deployment |
| **Ease of Setup** | Simpler, requires Python environment | More complex, requires Docker |
| **Isolation** | Runs in host environment | Containerized with dependencies |
| **Portability** | Less portable | Highly portable across systems |
| **Resource Usage** | Direct GPU access | Containerized GPU access |
| **UI Access** | Web browser | Web browser (when running Gradio) |
| **Customization** | Command-line arguments | Container environment and arguments |
| **Scaling** | Single instance | Can be adapted for container orchestration |

## Troubleshooting

### Common Gradio Issues

- **Port already in use**: Change the port using `--gradio_port <port_number>`
- **CUDA out of memory**: Try enabling memory optimization with `--save_memory` or reduce the number of frames/samples
- **Model loading failures**: Verify model paths and ensure models are downloaded

### Common Docker Issues

- **GPU not available**: Ensure NVIDIA Docker runtime is installed and configured
- **Permission issues**: Check user permissions in the container configuration
- **Port mapping issues**: Verify ports are correctly exposed in `ports.txt`

Sources:
- [opensora/serve/gradio_web_server.py:156-177](opensora/serve/gradio_web_server.py)
- [docker/docker_run.sh:23-35](docker/docker_run.sh)

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/serve/gradio_utils.py](opensora/serve/gradio_utils.py)
- [opensora/serve/gradio_web_server.py](opensora/serve/gradio_web_server.py)

</details>



This document describes the Gradio-based web interface provided by Open-Sora-Plan for interactive text-to-video and image-to-video generation. The web interface allows users to experiment with the trained models through a user-friendly UI without writing code. For deploying in Docker containers, see [Docker Environment](#7.2).

## Overview

The Open-Sora-Plan web interface is built using Gradio, a Python library for creating web UIs for machine learning models. The interface provides a simple way to interact with the trained video generation models by inputting text prompts and adjusting generation parameters.

```mermaid
flowchart TD
    subgraph "Web Interface Components"
        UI["Gradio Web UI"]
        SC["Style Controls"]
        PC["Parameter Controls"]
        EX["Example Prompts"]
        VP["Video Preview"]
    end
    
    subgraph "Core Generation Pipeline"
        CR["OpenSoraCaptionRefiner"]
        PP["Prompt Processing"]
        P["Pipeline"]
        SM["Sample Method"]
        VE["Video Enhancement"]
    end
    
    UI --> PC
    UI --> SC
    UI --> EX
    
    PC --> P
    SC --> PP
    EX --> PP
    
    PP --> CR
    CR --> P
    P --> SM
    SM --> VE
    VE --> VP
    VP --> UI
```

Sources: [opensora/serve/gradio_web_server.py:21-153](), [opensora/serve/gradio_utils.py:10-19]()

## User Interface Structure

The web interface provides a clean layout with input controls on the left and output display on the right, along with example prompts at the bottom to help users get started.

```mermaid
classDiagram
    class GradioWebServer {
        +generate(): function
        +demo: GradioBlocks
        +pipeline: Pipeline
        +caption_refiner_model: OpenSoraCaptionRefiner
        +enhance_video_model: VEnhancer
    }
    
    class UIComponents {
        +prompt: TextBox
        +seed: Slider
        +randomize_seed: Checkbox
        +num_frames: Slider
        +num_samples: Slider
        +guidance_scale: Slider
        +inference_steps: Slider
        +result: VideoPlayer
        +run_button: Button
        +examples: Examples
    }
    
    class GenerationParams {
        +prompt: string
        +seed: int
        +num_frames: int
        +num_samples: int
        +guidance_scale: float
        +num_inference_steps: int
        +randomize_seed: bool
    }
    
    GradioWebServer o-- UIComponents
    GradioWebServer --> GenerationParams
```

Sources: [opensora/serve/gradio_web_server.py:202-297]()

## Core Functionality

The web interface is centered around the `generate` function which processes user inputs and produces video outputs:

### Text-to-Video Generation Flow

```mermaid
sequenceDiagram
    participant User
    participant WebUI as "Gradio Web UI"
    participant Generate as "generate() function"
    participant Refiner as "Caption Refiner"
    participant Pipeline as "T2V Pipeline"
    participant Storage as "File Storage"
    
    User->>WebUI: Enter prompt and parameters
    WebUI->>Generate: Call with user inputs
    Generate->>Generate: Set seed
    
    alt Caption refiner enabled
        Generate->>Refiner: Process prompt
        Refiner-->>Generate: Return refined prompt
    end
    
    Generate->>Pipeline: Generate video with parameters
    Pipeline-->>Generate: Return video data
    
    alt Video enhancement enabled
        Generate->>Generate: Enhance video
    end
    
    Generate->>Storage: Save video to disk
    Generate-->>WebUI: Return file path
    WebUI-->>User: Display generated video
```

Sources: [opensora/serve/gradio_web_server.py:22-152]()

## Configuration Parameters

The web interface can be configured through command-line arguments when starting the server:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--model_path` | Path to the Open-Sora-Plan model | `LanguageBind/Open-Sora-Plan-v1.0.0` |
| `--version` | Model version | `v1_3` |
| `--caption_refiner` | Path to caption refiner model (optional) | `None` |
| `--ae` | Autoencoder model name | `CausalVAEModel_4x8x8` |
| `--ae_path` | Autoencoder model path | `CausalVAEModel_4x8x8` |
| `--save_img_path` | Directory to save generated videos | `./test_gradio` |
| `--fps` | Frames per second | `18` |
| `--enable_tiling` | Enable tiling to save memory | `False` |
| `--enhance_video` | Path to video enhancement model | `None` |
| `--gradio_port` | Port for the Gradio server | `11900` |

Sources: [opensora/serve/gradio_web_server.py:156-180]()

## User Controls

The interface provides several controls for users to customize the generation process:

### Input Parameters

- **Prompt**: Text description of the video to generate
- **Seed**: Random seed for reproducibility (or randomize option)
- **Num Frames**: Number of frames to generate (1-93)
- **Num Samples**: Number of videos to generate at once (1-4)
- **Guidance Scale**: Controls adherence to the prompt (1-10)
- **Inference Steps**: Number of denoising steps (10-200)

Sources: [opensora/serve/gradio_web_server.py:209-247]()

### Examples and Styles

The interface includes a variety of example prompts to help users get started with video generation:

- Detailed scene descriptions in both English and Chinese
- Various subjects including animals, landscapes, people, and fantasy scenes
- Different cinematographic styles

The system also supports different visual styles through prompt templates:

| Style | Description |
|-------|-------------|
| Default | High quality, detailed output |
| Cinematic | Film-like with bokeh, grain, and moody lighting |
| Photographic | 35mm photograph look with professional quality |
| Anime | Japanese animation style |
| Manga | Japanese comic style |
| Digital Art | Illustrative, painterly style |
| Pixel Art | Low-res, 8-bit style |
| Fantasy Art | Ethereal, magical, dreamy style |
| Neonpunk | Cyberpunk with neon colors and high contrast |
| 3D Model | Professional 3D render with dramatic lighting |

Sources: [opensora/serve/gradio_utils.py:45-134]()

## Implementation Details

The web interface is implemented through two main files:

1. `gradio_web_server.py`: Contains the main server implementation, including:
   - The `generate` function for video generation
   - Command line argument parsing
   - Pipeline initialization
   - Gradio UI component definition
   - Server configuration and launch

2. `gradio_utils.py`: Contains utility functions and constants:
   - Prompt templates
   - UI elements like logo and title
   - Example prompts
   - Style definitions

### Key Components Interaction

```mermaid
flowchart LR
    subgraph "Web Server"
        GS["gradio_web_server.py"]
        GU["gradio_utils.py"]
    end
    
    subgraph "Core Functions"
        GE["generate()"]
        PI["prepare_pipeline()"]
        CR["OpenSoraCaptionRefiner"]
        SU["sample_utils"]
        VE["VEnhancer"]
    end
    
    subgraph "Resources"
        PS["Prompt Styles"]
        EX["Example Prompts"]
        LG["Logo & Title"]
    end
    
    GS --> GE
    GS --> PI
    GS --> CR
    GS --> VE
    
    GU --> PS
    GU --> EX
    GU --> LG
    
    GS --> GU
    
    GE --> PI
    GE --> CR
    GE --> SU
    GE --> VE
```

Sources: [opensora/serve/gradio_web_server.py:1-306](), [opensora/serve/gradio_utils.py:1-134]()

## Usage Instructions

### Starting the Web Server

To start the web interface, run the `gradio_web_server.py` script with the desired configuration options:

```bash
python -m opensora.serve.gradio_web_server --model_path [MODEL_PATH] --gradio_port [PORT]
```

The server will be accessible at `http://0.0.0.0:[PORT]`.

### Generating Videos

1. Enter a text prompt describing the desired video
2. Adjust generation parameters as needed:
   - Set the number of frames (more frames = longer video)
   - Adjust guidance scale (higher = more adherence to prompt)
   - Set inference steps (more steps = higher quality but slower)
3. Click the "Run" button to start generation
4. Wait for the generation process to complete
5. The resulting video will be displayed in the interface and saved to the specified output directory

Sources: [opensora/serve/gradio_web_server.py:21-152](), [opensora/serve/gradio_web_server.py:250-297]()

## Prompt Refinement

When a caption refiner model is provided, the web interface can automatically enhance user prompts to improve generation results:

1. User enters a basic prompt
2. The `OpenSoraCaptionRefiner` processes the prompt to add details
3. The refined prompt is used for video generation
4. Both original and refined prompts are displayed in the console

This feature helps users achieve better results without needing to craft extremely detailed prompts manually.

Sources: [opensora/serve/gradio_web_server.py:46-49]()

## Video Enhancement

The interface optionally supports video enhancement when an enhancement model is provided:

1. The basic video is generated by the primary model
2. The enhancement model processes the video to improve quality, add frames, etc.
3. The enhanced video is returned to the user

This feature can improve the smoothness and visual quality of generated videos.

Sources: [opensora/serve/gradio_web_server.py:63-65](), [opensora/serve/gradio_web_server.py:190-194]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/LICENSE](docker/LICENSE)
- [docker/README.md](docker/README.md)
- [docker/build_docker.png](docker/build_docker.png)
- [docker/docker_build.sh](docker/docker_build.sh)
- [docker/docker_run.sh](docker/docker_run.sh)
- [docker/dockerfile.base](docker/dockerfile.base)
- [docker/packages.txt](docker/packages.txt)
- [docker/ports.txt](docker/ports.txt)
- [docker/postinstallscript.sh](docker/postinstallscript.sh)
- [docker/requirements.txt](docker/requirements.txt)
- [docker/run_docker.png](docker/run_docker.png)
- [docker/setup_env.sh](docker/setup_env.sh)

</details>



This document describes the Docker environment for developing, training, and running Open-Sora-Plan. Docker provides a consistent, isolated environment that ensures all dependencies and configurations are properly set up, eliminating compatibility issues across different development machines.

## Docker Environment Overview

The Docker setup for Open-Sora-Plan consists of several configuration files and scripts that work together to create a reproducible environment with all necessary dependencies pre-installed.

```mermaid
graph TD
    subgraph "Configuration Files"
        setup_env["setup_env.sh\n(Environment Variables)"]
        requirements["requirements.txt\n(Python Packages)"]
        packages["packages.txt\n(System Packages)"]
        ports["ports.txt\n(Port Mappings)"]
        postinstall["postinstallscript.sh\n(Custom Setup)"]
    end

    subgraph "Docker Scripts"
        docker_build["docker_build.sh\n(Build Script)"]
        dockerfile["dockerfile.base\n(Image Definition)"]
        docker_run["docker_run.sh\n(Container Launch)"]
    end

    subgraph "Runtime"
        docker_image["open_sora_plan:dev\n(Docker Image)"]
        container["Container\n(Runtime Environment)"]
    end
    
    setup_env --> docker_build
    docker_build --> dockerfile
    dockerfile --> docker_image
    docker_image --> docker_run
    docker_run --> container
    
    requirements --> dockerfile
    packages --> dockerfile
    ports --> docker_run
    postinstall --> dockerfile
```

Sources: [docker/README.md](), [docker/docker_build.sh](), [docker/docker_run.sh](), [docker/dockerfile.base]()

## Docker Environment and Open-Sora-Plan Integration

The Docker container provides the runtime environment for all Open-Sora-Plan components, with proper access to system resources:

```mermaid
graph TD
    subgraph "Docker Container Runtime"
        VAE["Video Autoencoder\n(WFVAE/CausalVideoVAE)"]
        DM["Diffusion Models\n(OpenSoraDiffusionModel)"]
        PR["Text Processing\n(OpenSoraCaptionRefiner)"]
        Training["Data & Training\n(T2V_dataset/LengthGroupedSampler)"]
        Interface["Web Interface\n(Gradio UI)"]
    end
    
    subgraph "Host System Resources"
        GPU["GPU Resources\n(CUDA)"]
        Storage["File System\n(Code & Data)"]
        Network["Network Interfaces\n(Port 6006)"]
    end
    
    GPU --> VAE
    GPU --> DM
    GPU --> Training
    Storage --> VAE
    Storage --> DM
    Storage --> PR
    Storage --> Training
    Storage --> Interface
    Network --> Interface
```

Sources: [docker/docker_run.sh](), [docker/ports.txt]()

## Building and Running the Docker Environment

### Building the Docker Image

To build the Docker image, run:

```bash
cd docker
bash docker_build.sh
```

This script:
1. Sources configuration variables from `setup_env.sh`
2. Builds a Docker image with the tag specified in `setup_env.sh` (default: `open_sora_plan:dev`)
3. Installs all dependencies specified in the configuration files

Sources: [docker/docker_build.sh](), [docker/setup_env.sh]()

### Running a Docker Container

To run a Docker container using the built image:

```bash
cd docker
bash docker_run.sh
```

This script:
1. Checks if a container with the image is already running
2. If a container is running, connects to it
3. If no container is running, starts a new one with:
   - GPU access enabled (`--gpus all`)
   - Current directory mounted at `/home/developer/workspace`
   - Ports exposed as specified in `ports.txt`
4. Provides an interactive shell inside the container

Sources: [docker/docker_run.sh](), [docker/setup_env.sh]()

## Configuration Files

### setup_env.sh

This file defines environment variables used by the Docker scripts:

```bash
# Docker tag for new build image
TAG=open_sora_plan:dev

# Base docker image tag used by docker build
BASE_TAG=nvcr.io/nvidia/pytorch:23.05-py3

# User name used in docker container
USER_NAME=developer

# User password used in docker container
USER_PASSWD=666666
```

You can modify these values to customize your Docker environment.

Sources: [docker/setup_env.sh]()

### requirements.txt

This file lists Python dependencies installed in the Docker image. Key packages include:

| Category | Packages |
|----------|----------|
| Deep Learning | torch==2.0.1, torchvision==0.15.2, pytorch-lightning==1.4.2 |
| Transformers | transformers==4.32.0, diffusers==0.24.0, accelerate==0.21.0 |
| Video Processing | av==11.0.0, decord==0.6.0, pytorchvideo==0.1.5 |
| Image Processing | opencv-python==4.9.0.80, opencv-python-headless==4.9.0.80, pillow==10.2.0 |
| Data Science | numpy==1.24.4, pandas==2.0.3, scipy==1.10.1, scikit-learn==1.3.2 |
| Utilities | tqdm==4.66.2, PyYAML==6.0.1, tensorboard==2.14.0 |
| Web & API | fastapi==0.110.0, uvicorn==0.27.1 |

Sources: [docker/requirements.txt]()

### packages.txt

This file lists system packages to be installed:

```
wget
curl
git
```

Sources: [docker/packages.txt]()

### ports.txt

This file defines port mappings for the Docker container:

```
-p 6006:6006
```

Port 6006 is typically used for TensorBoard and web interfaces.

Sources: [docker/ports.txt]()

### postinstallscript.sh

This script contains commands to run after installing packages. By default, it's empty but can be customized for additional setup steps.

Sources: [docker/postinstallscript.sh]()

## Customizing the Docker Environment

### Using a Different Base Image

To use a different base image, edit the `BASE_TAG` variable in `setup_env.sh`. The default uses NVIDIA's PyTorch image:

```bash
BASE_TAG=nvcr.io/nvidia/pytorch:23.05-py3
```

You can use other versions or completely different base images.

### Adding Dependencies

To add Python packages, edit `requirements.txt`:
```
your-package==version
```

To add system packages, edit `packages.txt`:
```
your-package
```

### Exposing Additional Ports

To expose additional ports, add them to `ports.txt`:
```
-p host-port:container-port
```

### Custom Setup Commands

For additional setup steps, add commands to `postinstallscript.sh`.

## Development Workflow

The Docker container mounts the current working directory at `/home/developer/workspace`. This means:

1. You can edit code on your host machine using your preferred editor/IDE
2. Changes are immediately reflected inside the container
3. You can run and test code inside the container with GPU support

### Common Operations Inside the Container

Training a model:
```bash
cd /home/developer/workspace
python train.py --config configs/your_config.yaml
```

Running inference:
```bash
python generate.py --prompt "Your text prompt" 
```

Starting the web interface (accessible at http://localhost:6006 from your host):
```bash
python app.py
```

## Troubleshooting

### Container Fails to Start

Possible causes:
- GPU not available: Verify NVIDIA drivers and Docker are properly installed
- Port conflicts: Check if port 6006 is already in use
- Permission issues: Ensure Docker has appropriate permissions

### Image Fails to Build

Possible causes:
- Network issues: Check internet connectivity
- Base image unavailable: Verify the base image exists and is accessible
- Dependency conflicts: Look for conflicting package versions in requirements.txt

### Checking Container Logs

To view logs from a running container:
```bash
docker logs <container_id>
```

To get a shell in a running container without using `docker_run.sh`:
```bash
docker exec -it <container_id> bash
```

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/__init__.py](opensora/__init__.py)
- [opensora/dataset/transform.py](opensora/dataset/transform.py)
- [opensora/models/text_encoder/__init__.py](opensora/models/text_encoder/__init__.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [pyproject.toml](pyproject.toml)

</details>



This page provides detailed technical reference information for developers working with the Open-Sora-Plan codebase. It serves as a technical foundation for understanding the project structure, dependencies, utilities, and hardware optimizations used throughout the system.

For an overview of the architecture, see [Architecture](#2). For information on specific model components, see [Core Components](#3).

## 1. Project Configuration Overview

Open-Sora-Plan is built using Python with PyTorch as its primary framework. The project uses a standard Python package structure with dependencies defined in `pyproject.toml`.

### 1.1. Dependencies and Requirements

The project has extensive dependencies that can be categorized as follows:

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        torch["torch (2.1.0)"]
        torchvision["torchvision (0.16.0)"]
        xformers["xformers (0.0.22.post7)"]
        diffusers["diffusers (0.30.2)"]
        transformers["transformers (4.44.2)"]
    end
    
    subgraph "Training and Optimization"
        accelerate["accelerate (0.34.0)"]
        deepspeed["deepspeed (0.12.6)"]
        wandb["wandb (0.16.3)"]
        tensorboard["tensorboard (2.14.0)"]
    end
    
    subgraph "Data Processing"
        decord["decord (0.6.0)"]
        av["av (11.0.0)"]
        cv["opencv-python (4.9.0.80)"]
        albumentations["albumentations (1.4.0)"]
        moviepy["moviepy (1.0.3)"]
    end
    
    subgraph "IO and Utilities"
        gradio["gradio (4.0.0)"]
        fastapi["fastapi (0.110.0)"]
        pydantic["pydantic (2.6.4)"]
        omegaconf["omegaconf (2.1.1)"]
    end
    
    Core["Core Project Code"] --> torch
    Core --> torchvision
    Core --> transformers
    Core --> diffusers
    Core --> xformers
    
    torch --> accelerate
    torch --> deepspeed
    
    Core --> wandb
    Core --> tensorboard
    
    Core --> decord
    Core --> av
    Core --> cv
    Core --> albumentations
    
    Core --> gradio
    Core --> fastapi
```

The project requires Python 3.8 or higher and has specific version requirements for each dependency as shown in the diagram above. The full dependency list can be found in [pyproject.toml:15-25]().

### 1.2. Development Dependencies

For development, the project uses:
- mypy (1.8.0) for static type checking [pyproject.toml:29]()

The project's configuration includes mypy settings for enforcing type checking:

```
[tool.mypy]
warn_return_any = true
warn_unused_configs = true
ignore_missing_imports = true
disallow_untyped_calls = true
check_untyped_defs = true
no_implicit_optional = true
```

Sources: [pyproject.toml:42-49]()

## 2. Supported Text Encoders

Open-Sora-Plan supports multiple text encoders for converting text prompts into embeddings that can be used by the diffusion model.

```mermaid
flowchart LR
    subgraph "Text Encoders"
        direction TB
        T5["T5Wrapper"] --> T5Models["- google/mt5-xl
                                    - google/mt5-xxl
                                    - google/umt5-xl
                                    - google/umt5-xxl
                                    - google/t5-v1_1-xl
                                    - DeepFloyd/t5-v1_1-xxl"]
        
        CLIP["CLIPWrapper"] --> CLIPModels["- openai/clip-vit-large-patch14
                                          - laion/CLIP-ViT-bigG-14-laion2B-39B-b160k"]
    end
    
    TE["text_encoder dictionary"] --> T5
    TE --> CLIP
    
    get_text_warpper["get_text_warpper()"] --> TE
```

The system supports two main families of text encoders:

1. **T5-based models** - These include various sizes of MT5, UMT5, and T5-v1_1 models
2. **CLIP-based models** - These include the standard CLIP model and LAION's BigG variant

The text encoder to use is selected through the `get_text_warpper()` function, which maps model names to the appropriate wrapper class.

Sources: [opensora/models/text_encoder/__init__.py:1-24]()

## 3. Core Utilities

The Open-Sora-Plan codebase includes extensive utility functions for training, distributed processing, gradient handling, and more.

### 3.1. Training Utilities

```mermaid
classDiagram
    class GradientUtils {
        +get_grad_norm(parameters, norm_type)
        +clip_grad_norm_(parameters, max_norm, norm_type, error_if_nonfinite, clip_grad)
    }
    
    class DistributedUtils {
        +setup_distributed(backend, port)
        +cleanup()
        +set_seed(seed, rank, device_specific)
    }
    
    class ModelUtils {
        +update_ema(ema_model, model, decay)
        +requires_grad(model, flag)
    }
    
    class LoggingUtils {
        +create_logger(logging_dir)
        +create_tensorboard(tensorboard_dir)
        +write_tensorboard(writer, *args)
        +monitor_npu_power()
        +get_npu_power()
    }
    
    class MiscUtils {
        +get_experiment_dir(root_dir, args)
        +get_precision(args)
        +collect_env()
        +explicit_uniform_sampling(T, n, rank, bsz, device)
    }
    
    class TextUtils {
        +text_preprocessing(text, support_Chinese)
        +clean_caption(caption, support_Chinese)
        +basic_clean(text)
    }
```

The training utilities include functions for:

1. **Gradient handling** - Functions to get gradient norms and clip gradients to prevent exploding gradients
2. **Distributed processing** - Setup for distributed training across multiple GPUs or nodes
3. **Model utilities** - EMA (Exponential Moving Average) updates for model parameters
4. **Logging** - Creating loggers and TensorBoard writers for tracking training progress
5. **Text processing** - Functions to clean and preprocess text prompts

Sources: [opensora/utils/utils.py:77-112](), [opensora/utils/utils.py:115-169](), [opensora/utils/utils.py:271-290](), [opensora/utils/utils.py:201-265](), [opensora/utils/utils.py:370-490]()

### 3.2. Distributed Training Support

```mermaid
flowchart TD
    subgraph "Distributed Training Initialization"
        setup_distributed["setup_distributed()"]
        SLURM["SLURM Environment Detection"]
        PyTorchDist["PyTorch Distributed Environment"]
        DistInit["dist.init_process_group()"]
    end
    
    subgraph "Training Loop Components"
        clip_grad_norm_["clip_grad_norm_()"]
        update_ema["update_ema()"]
        ExplicitSampling["explicit_uniform_sampling()"]
    end
    
    subgraph "Logging and Monitoring"
        create_logger["create_logger()"]
        create_tensorboard["create_tensorboard()"]
        monitor_npu_power["monitor_npu_power()"]
    end
    
    setup_distributed --> SLURM
    setup_distributed --> PyTorchDist
    SLURM --> DistInit
    PyTorchDist --> DistInit
    
    DistInit --> clip_grad_norm_
    DistInit --> ExplicitSampling
    
    clip_grad_norm_ --> update_ema
    
    DistInit --> create_logger
    DistInit --> create_tensorboard
    create_tensorboard --> monitor_npu_power
```

The system supports distributed training through PyTorch's Distributed Data Parallel (DDP). The setup process:

1. Detects whether running in a SLURM environment or using PyTorch's distributed launch
2. Sets appropriate environment variables for the master address and port
3. Initializes the process group with the specified backend (defaulting to NCCL)

Special handling is included for gradient operations in a distributed setting, with utilities to ensure consistent gradient clipping and EMA updates across all processes.

Sources: [opensora/utils/utils.py:311-344](), [opensora/utils/utils.py:115-169](), [opensora/utils/utils.py:271-282]()

## 4. Data Transformation Pipeline

The Open-Sora-Plan includes a comprehensive set of video transformation utilities to prepare data for the model.

```mermaid
flowchart LR
    subgraph "Basic Video Operations"
        crop["crop()"]
        resize["resize()"]
        center_crop["center_crop()"]
        hflip["hflip()"]
        to_tensor["to_tensor()"]
        normalize["normalize()"]
    end
    
    subgraph "Transform Classes"
        ToTensorVideo["ToTensorVideo"]
        NormalizeVideo["NormalizeVideo"]
        RandomHorizontalFlipVideo["RandomHorizontalFlipVideo"]
        CenterCropVideo["CenterCropVideo"]
        RandomCropVideo["RandomCropVideo"]
        UCFCenterCropVideo["UCFCenterCropVideo"]
        LongSideResizeVideo["LongSideResizeVideo"]
        CenterCropResizeVideo["CenterCropResizeVideo"]
    end
    
    subgraph "Temporal Sampling"
        TemporalRandomCrop["TemporalRandomCrop"]
        DynamicSampleDuration["DynamicSampleDuration"]
    end
    
    subgraph "Text Augmentation"
        text_preprocessing["text_preprocessing()"]
        add_masking_notice["add_masking_notice()"]
        add_aesthetic_notice_video["add_aesthetic_notice_video()"]
        add_webvid_watermark_notice["add_webvid_watermark_notice()"]
    end
    
    crop --> RandomCropVideo
    crop --> CenterCropVideo
    resize --> LongSideResizeVideo
    resize --> CenterCropResizeVideo
    center_crop --> CenterCropVideo
    center_crop --> UCFCenterCropVideo
    hflip --> RandomHorizontalFlipVideo
    to_tensor --> ToTensorVideo
    normalize --> NormalizeVideo
```

The transformation pipeline includes utilities for:

1. **Spatial transformations** - Cropping, resizing, and flipping video frames
2. **Temporal transformations** - Sampling frames from videos at random or specific intervals
3. **Normalization** - Converting pixel values to the appropriate range and normalizing by mean/std
4. **Text augmentation** - Adding notices about masking, watermarks, or aesthetic quality to captions

These transformations can be composed using PyTorch's transforms.Compose to create a complete preprocessing pipeline for training data.

Sources: [opensora/dataset/transform.py:12-51](), [opensora/dataset/transform.py:219-501](), [opensora/dataset/transform.py:602-636](), [opensora/dataset/transform.py:638-785]()

## 5. Hardware and Performance Optimization

Open-Sora-Plan includes optimizations for different hardware platforms and techniques to improve memory efficiency and training speed.

```mermaid
flowchart TD
    subgraph "Hardware Support"
        GPU["CUDA GPUs"]
        NPU["Huawei NPUs"]
    end
    
    subgraph "Memory Optimizations"
        GradientCheckpointing["gradient_checkpointing"]
        MixedPrecision["mixed_precision (fp16/bf16)"]
        Compile["torch.compile()"]
    end
    
    subgraph "Distributed Training"
        DDP["DistributedDataParallel"]
        DeepSpeed["DeepSpeed Integration"]
    end
    
    subgraph "Performance Monitoring"
        Tensorboard["TensorBoard"]
        WandB["Weights & Biases"]
        NPUMonitor["NPU Power Monitoring"]
    end
    
    GPU --> DDP
    NPU --> DDP
    
    DDP --> DeepSpeed
    
    GPU --> MixedPrecision
    NPU --> MixedPrecision
    
    MixedPrecision --> get_precision["get_precision()"]
    
    DDP --> WandB
    DDP --> Tensorboard
    
    NPU --> NPUMonitor
    NPUMonitor --> WandB
```

Key optimizations and hardware support features include:

1. **Mixed precision training** - Support for FP16 and BF16 to reduce memory usage and increase speed
2. **Gradient checkpointing** - Trades computation for memory by recomputing intermediate activations
3. **torch.compile support** - Uses PyTorch 2.0's compilation for faster training
4. **NPU monitoring** - Special support for monitoring Huawei NPU power consumption
5. **DeepSpeed integration** - Advanced distributed training optimizations

The system detects and configures the appropriate precision based on the arguments provided, with the `get_precision()` function mapping string arguments to PyTorch dtype values.

Sources: [opensora/utils/utils.py:188-195](), [opensora/utils/utils.py:240-265](), [opensora/utils/utils.py:172-186]()

## 6. Command-line Configuration

The system uses command-line arguments extensively for configuration, with utilities to process these arguments and create appropriate experiment directories and setup.

```mermaid
flowchart LR
    subgraph "Command Arguments"
        attention_mode["attention_mode"]
        gradient_checkpointing["gradient_checkpointing"]
        mixed_precision["mixed_precision"]
        max_image_size["max_image_size"]
        use_compile["use_compile"]
    end
    
    subgraph "Configuration Functions"
        get_experiment_dir["get_experiment_dir()"]
        get_precision["get_precision()"]
    end
    
    subgraph "Directory Structure"
        ExperimentDir["Experiment Directory"]
        LoggingDir["Logging Directory"]
        TensorboardDir["Tensorboard Directory"]
    end
    
    attention_mode --> get_experiment_dir
    gradient_checkpointing --> get_experiment_dir
    mixed_precision --> get_experiment_dir
    max_image_size --> get_experiment_dir
    use_compile --> get_experiment_dir
    
    mixed_precision --> get_precision
    
    get_experiment_dir --> ExperimentDir
    ExperimentDir --> LoggingDir
    ExperimentDir --> TensorboardDir
    
    get_precision --> model["Model Configuration"]
```

The `get_experiment_dir()` function creates a directory name based on the provided arguments, appending suffixes to indicate which optimizations are enabled. This helps keep track of different experimental configurations during development.

The `get_precision()` function maps string precision arguments to PyTorch dtype values:
- "bf16" → torch.bfloat16
- "fp16" → torch.float16
- others → torch.float32

Sources: [opensora/utils/utils.py:172-195]()

## 7. Summary

This Technical Reference provides developers with the essential information needed to understand and work with the Open-Sora-Plan codebase. The project follows standard Python package practices while incorporating advanced PyTorch-based training and distributed computing techniques.

For more detailed information on specific components:
- See [Project Configuration](#8.1) for details on dependencies and project structure
- See [Training Utilities](#8.2) for more information on utility functions used in training
- See [Hardware Support](#8.3) for details on GPU and NPU support

Sources: [pyproject.toml:1-49](), [opensora/utils/utils.py:1-501](), [opensora/models/text_encoder/__init__.py:1-24](), [opensora/dataset/transform.py:1-896]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/dataset/transform.py](opensora/dataset/transform.py)
- [opensora/models/text_encoder/__init__.py](opensora/models/text_encoder/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides an overview of the Open-Sora-Plan project structure, dependencies, and configuration settings. It covers the essential information needed for developers to understand the project setup and requirements. For information about specific training utilities, please refer to [Training Utilities](#8.2).

## Project Overview

Open-Sora-Plan is structured as a Python package named `opensora`, currently at version 1.3.0. The project aims to reproduce OpenAI's Sora model for text-to-video and image-to-video generation capabilities.

### Project Structure Diagram

```mermaid
graph TD
    opensora["opensora (root package)"] --> models["models/"]
    opensora --> dataset["dataset/"]
    models --> text_encoder["text_encoder/"]
    models --> diffusion_models["diffusion_models/"]
    models --> vae_models["vae_models/"] 
    dataset --> transform["transform.py"]
```

Sources: [pyproject.toml:5-40]()

## Dependencies

Open-Sora-Plan relies on a comprehensive set of dependencies to support its video generation capabilities. These dependencies are defined in the project's `pyproject.toml` file.

### Core Dependencies Table

| Category | Key Dependencies |
|----------|-----------------|
| **Machine Learning** | `torch==2.1.0`, `torchvision==0.16.0`, `diffusers==0.30.2`, `transformers==4.44.2`, `xformers==0.0.22.post7` |
| **Video Processing** | `av==11.0.0`, `decord==0.6.0`, `pytorchvideo==0.1.5`, `moviepy==1.0.3`, `scikit-video==1.1.11` |
| **Image Processing** | `pillow==10.2.0`, `opencv-python==4.9.0.80`, `albumentations==1.4.0` |
| **Text Processing** | `tokenizers==0.19.1`, `sentencepiece==0.1.99`, `ftfy==6.1.3`, `regex==2024.7.24` |
| **Distributed Training** | `accelerate==0.34.0`, `deepspeed==0.12.6` |
| **Visualization** | `wandb==0.16.3`, `tensorboard==2.14.0`, `gradio==4.0.0`, `matplotlib==3.7.5` |

Sources: [pyproject.toml:15-25]()

## Text Encoders

The project supports multiple text encoder models which are used for converting text prompts into embeddings. These are defined in the `text_encoder` dictionary within the `opensora/models/text_encoder/__init__.py` file.

### Text Encoder Structure Diagram

```mermaid
graph TD
    subgraph "Text Encoder Registry"
        text_encoder["text_encoder dictionary"] 
    end
    
    subgraph "Wrapper Classes"
        T5W["T5Wrapper"]
        CLIPW["CLIPWrapper"]
    end
    
    subgraph "T5 Models"
        MT5XL["google/mt5-xl"]
        MT5XXL["google/mt5-xxl"]
        UMT5XL["google/umt5-xl"]
        UMT5XXL["google/umt5-xxl"]
        T5V1XL["google/t5-v1_1-xl"]
        T5V1XXL["DeepFloyd/t5-v1_1-xxl"]
    end
    
    subgraph "CLIP Models"
        CLIPVIT["openai/clip-vit-large-patch14"]
        CLIPBIGG["laion/CLIP-ViT-bigG-14-laion2B-39B-b160k"]
    end
    
    MT5XL --> T5W
    MT5XXL --> T5W
    UMT5XL --> T5W
    UMT5XXL --> T5W
    T5V1XL --> T5W
    T5V1XXL --> T5W
    
    CLIPVIT --> CLIPW
    CLIPBIGG --> CLIPW
    
    T5W --> text_encoder
    CLIPW --> text_encoder
    
    text_encoder --> get_text_warpper["get_text_warpper() function"]
```

Sources: [opensora/models/text_encoder/__init__.py:1-24]()

## Video Transformation Pipeline

The project includes a comprehensive video transformation pipeline for preprocessing video data, which is essential for both training and inference. The transformations are defined in `transform.py`.

### Key Transformation Classes

- `ToTensorVideo`: Converts video frames to tensors in the range [0, 1]
- `NormalizeVideo`: Normalizes video frames using mean and standard deviation
- `RandomHorizontalFlipVideo`: Performs horizontal flipping with a specified probability
- `CenterCropVideo`: Crops the center of video frames
- `UCFCenterCropVideo`: Specialized cropping for UCF video dataset
- `LongSideResizeVideo`: Resizes based on the long side of the video
- `MaxHWResizeVideo`: Resizes video while maintaining aspect ratio within a maximum area
- `SpatialStrideCropVideo`: Crops video frames based on stride

Sources: [opensora/dataset/transform.py:43-447]()

## Build System Configuration

The project uses setuptools for building and packaging. The build configuration is specified in the `pyproject.toml` file.

### Build Requirements
- `setuptools>=61.0` (required for building)
- Build backend: `setuptools.build_meta`

### Package Exclusions
The following directories are excluded from the package distribution:
- `assets/`
- `docker/`
- `docs/`
- `scripts/`

Sources: [pyproject.toml:1-40]()

## Development Tools

Open-Sora-Plan includes configuration for development tools to maintain code quality.

### MyPy Configuration
The project uses MyPy for static type checking with the following options:
```
warn_return_any = true
warn_unused_configs = true
ignore_missing_imports = true
disallow_untyped_calls = true
check_untyped_defs = true
no_implicit_optional = true
```

Sources: [pyproject.toml:42-48]()

## Integration with System Architecture

The following diagram illustrates how project configuration components integrate with the overall Open-Sora-Plan system architecture:

```mermaid
graph TD
    subgraph "Project Configuration Components"
        PyprojectTOML["pyproject.toml"] -- "defines" --> Dependencies["Python Dependencies"]
        PyprojectTOML -- "defines" --> ProjectStructure["Package Structure"]
        PyprojectTOML -- "configures" --> BuildSettings["Build System"]
        MyPyConfig["MyPy Configuration"] -- "supports" --> DevWorkflow["Development Workflow"]
    end
    
    subgraph "Core System Components"
        TextEnc["Text Encoders (CLIPWrapper, T5Wrapper)"]
        VAEModels["Video VAE Models (WFVAE, CausalVideoVAE)"]
        DiffModels["Diffusion Models (OpenSoraDiffusionModel)"]
        DatasetClasses["Dataset Classes (T2V_dataset)"]
        TransformClasses["Transformation Classes"]
    end
    
    subgraph "User Interfaces"
        GradioWebUI["Gradio Web Interface"]
        CommandLine["Command Line Tools"]
    end
    
    Dependencies -- "enables" --> TextEnc
    Dependencies -- "enables" --> VAEModels
    Dependencies -- "enables" --> DiffModels
    Dependencies -- "enables" --> TransformClasses
    
    Dependencies -- "supports" --> GradioWebUI
    Dependencies -- "supports" --> CommandLine
    
    ProjectStructure -- "organizes" --> TextEnc
    ProjectStructure -- "organizes" --> VAEModels
    ProjectStructure -- "organizes" --> DiffModels
    ProjectStructure -- "organizes" --> DatasetClasses
    ProjectStructure -- "organizes" --> TransformClasses
    
    DevWorkflow -- "improves" --> TextEnc
    DevWorkflow -- "improves" --> VAEModels
    DevWorkflow -- "improves" --> DiffModels
```

Sources: [pyproject.toml:1-48](), [opensora/models/text_encoder/__init__.py:1-24](), [opensora/dataset/transform.py:12-736]()

---

# Page: Training Utilities

# Training Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [opensora/__init__.py](opensora/__init__.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)

</details>



This document provides a detailed reference for utility functions used in the Open-Sora-Plan training system. These utilities enable efficient training, distributed computation, logging, and monitoring of training processes for the text-to-video and image-to-video generation models.

For information about the training processes themselves, see [Text-to-Video Training](#5.1) and [Image-to-Video Training](#5.2).

## 1. Gradient Management Utilities

The Open-Sora-Plan codebase includes specialized functions to handle gradient computation, norm calculation, and gradient clipping, which are essential for stable training of large diffusion models.

### 1.1 Gradient Norm Calculation

The `get_grad_norm` function calculates the norm of gradients across all parameters in a model:

```mermaid
flowchart LR
    subgraph "get_grad_norm"
        A["Input parameters"] --> B["Extract gradients"]
        B --> C["Calculate norm by type"]
        C -->|"norm_type = inf"| D["Max absolute value"]
        C -->|"norm_type = 2.0"| E["L2 norm"]
        D --> F["Return total norm"]
        E --> F
    end
```

This function supports different norm types, including L2 norm (default) and infinity norm. It handles tensors that may be distributed across different devices.

Sources: [opensora/utils/utils.py:77-112]()

### 1.2 Gradient Clipping

The `clip_grad_norm_` function clips gradient values to prevent exploding gradients during training:

```mermaid
flowchart TD
    A["Input parameters, max_norm, norm_type"] --> B["Extract gradients"]
    B --> C["Calculate total norm"]
    C --> D{"clip_grad=True?"}
    D -->|"Yes"| E{"Is norm finite?"}
    E -->|"No and error_if_nonfinite=True"| F["Raise RuntimeError"]
    E -->|"Yes or error_if_nonfinite=False"| G["Calculate clip coefficient"]
    G --> H["Clamp coefficient to max 1.0"]
    H --> I["Apply to all gradients"]
    D -->|"No"| J["Skip clipping"]
    I --> K["Return total norm"]
    J --> K
```

This function is adapted from PyTorch's built-in utility but includes additional functionality such as an option to disable clipping while still calculating the norm.

Sources: [opensora/utils/utils.py:115-169]()

## 2. Distributed Training Utilities

Open-Sora-Plan leverages distributed training across multiple GPUs or NPUs for faster model development. Several utilities facilitate this process.

### 2.1 Distributed Setup

The `setup_distributed` function initializes the distributed training environment:

```mermaid
flowchart TD
    A["setup_distributed(backend, port)"] --> B{"Environment check"}
    B -->|"Using SLURM"| C["Extract SLURM environment variables"]
    C --> D["Set MASTER_PORT, MASTER_ADDR, etc."]
    B -->|"Using torch.distributed.launch"| E["Extract rank and world_size from env"]
    D --> F["Initialize process group"]
    E --> F
    F --> G["Return"]
```

This function supports both SLURM-based and PyTorch's distributed launch methods, automatically configuring the necessary environment variables and initializing the process group.

Sources: [opensora/utils/utils.py:311-345]()

### 2.2 Random Seed Management

The `set_seed` function ensures reproducibility across distributed processes:

```mermaid
flowchart LR
    A["set_seed(seed, rank, device_specific)"] --> B{"device_specific?"}
    B -->|"True"| C["Add rank to seed"]
    B -->|"False"| D["Use seed as is"]
    C --> E["Set random seeds"]
    D --> E
    E --> F["Set Python random"]
    E --> G["Set NumPy random"]
    E --> H["Set PyTorch CPU/CUDA random"]
    E --> I["Set CUDNN deterministic"]
```

When `device_specific` is enabled, each distributed rank receives a different but deterministic seed, enabling diverse but reproducible behavior across processes.

Sources: [opensora/utils/utils.py:300-309]()

### 2.3 Distributed Training Helper Functions

| Function | Description | Source |
|----------|-------------|--------|
| `cleanup()` | Terminates the distributed process group | [opensora/utils/utils.py:292-296]() |
| `requires_grad(model, flag)` | Sets requires_grad flag for all model parameters | [opensora/utils/utils.py:284-289]() |
| `explicit_uniform_sampling(T, n, rank, bsz, device)` | Distributes timestep sampling across ranks | [opensora/utils/utils.py:47-69]() |

## 3. Model Management Utilities

### 3.1 EMA Model Updates

Exponential Moving Average (EMA) is a crucial technique for stabilizing training in diffusion models. The `update_ema` function handles this:

```mermaid
flowchart LR
    subgraph "update_ema"
        A["ema_model"] --> B["Extract parameters"]
        C["model"] --> D["Extract parameters"]
        B --> E["Apply EMA update formula"]
        D --> E
        E --> F["ema_param = decay * ema_param + (1-decay) * param"]
    end
```

This function performs a weighted average between the EMA model parameters and the current model parameters, controlled by a decay rate (typically 0.9999).

Sources: [opensora/utils/utils.py:271-282]()

### 3.2 Precision Management

The `get_precision` function determines the appropriate precision dtype based on mixed precision settings:

| Mixed Precision Setting | PyTorch Dtype |
|-------------------------|---------------|
| "bf16" | torch.bfloat16 |
| "fp16" | torch.float16 |
| default | torch.float32 |

Sources: [opensora/utils/utils.py:188-195]()

## 4. Logging and Monitoring Utilities

The Open-Sora-Plan codebase includes comprehensive logging and monitoring utilities to track training progress.

### 4.1 Logger Creation

The `create_logger` function sets up logging that writes to both console and a log file:

```mermaid
flowchart TD
    A["create_logger(logging_dir)"] --> B{"Is rank 0?"}
    B -->|"Yes"| C["Configure real logger"]
    C --> D["Set up console handler"]
    C --> E["Set up file handler"]
    B -->|"No"| F["Create dummy logger with NullHandler"]
    D --> G["Return logger"]
    E --> G
    F --> G
```

Only the main process (rank 0) performs actual logging to avoid duplicate entries in distributed training.

Sources: [opensora/utils/utils.py:201-218]()

### 4.2 TensorBoard Integration

TensorBoard integration is provided through:

| Function | Description |
|----------|-------------|
| `create_tensorboard(tensorboard_dir)` | Creates a TensorBoard writer on rank 0 | 
| `write_tensorboard(writer, *args)` | Writes scalar values to TensorBoard |

Sources: [opensora/utils/utils.py:221-239]()

### 4.3 Hardware Monitoring

For systems using Huawei NPUs, power consumption monitoring is available:

```mermaid
flowchart LR
    A["monitor_npu_power()"] -->|"loop while wandb.run exists"| B["get_npu_power()"]
    B --> C["Parse npu-smi output"]
    C --> D["Extract power data"]
    D --> E["Log to wandb"]
    E -->|"sleep 10 seconds"| B
```

This enables real-time tracking of hardware resource usage during training.

Sources: [opensora/utils/utils.py:240-265]()

## 5. Environment and Configuration Utilities

### 5.1 Environment Collection

The `collect_env()` function gathers information about the training environment:

```mermaid
flowchart TD
    A["collect_env()"] --> B["Collect base environment info"]
    B --> C["Add git hash"]
    C --> D["Print environment info"]
    D --> E["Print CUDA arch list"]
    E --> F["Print CUDA version"]
```

This information is valuable for debugging and reproducing training setups.

Sources: [opensora/utils/utils.py:352-366]()

### 5.2 Experiment Directory Management

The `get_experiment_dir` function creates appropriate directory names based on training configuration:

```
root_dir/
  ├── [+"-Compile" if args.use_compile]
  ├── [+"-{args.attention_mode.upper()}" if args.attention_mode]
  ├── [+"-Gc" if args.gradient_checkpointing]
  ├── [+"-{args.mixed_precision.upper()}" if args.mixed_precision]
  └── [+"-{args.max_image_size}"]
```

This standardized naming convention helps organize different training runs.

Sources: [opensora/utils/utils.py:172-186]()

## 6. Text Processing Utilities

Open-Sora-Plan includes text preprocessing utilities adapted from the Pixart-alpha project for handling text prompts.

### 6.1 Caption Cleaning

The `clean_caption` function performs comprehensive text normalization:

```mermaid
flowchart TD
    A["clean_caption(caption, support_Chinese)"] --> B["Basic normalization"]
    B --> C["Remove URLs"]
    C --> D["Remove HTML"]
    D --> E["Remove user handles"]
    E --> F{"support_Chinese?"}
    F -->|"No"| G["Remove Chinese characters"]
    F -->|"Yes"| H["Preserve Chinese characters"]
    G --> I["Normalize punctuation"]
    H --> I
    I --> J["Clean special patterns"]
    J --> K["Return cleaned caption"]
```

This ensures consistent text inputs across training and inference.

Sources: [opensora/utils/utils.py:385-491]()

### 6.2 Text Preprocessing Pipeline

The main text preprocessing function combines multiple cleaning steps:

| Function | Description |
|----------|-------------|
| `text_preprocessing(text, support_Chinese)` | Entry point for text preprocessing |
| `basic_clean(text)` | Performs basic text cleanup using ftfy and HTML unescaping |
| `clean_caption(caption, support_Chinese)` | Comprehensive caption cleaning |

Sources: [opensora/utils/utils.py:375-378](), [opensora/utils/utils.py:380-383](), [opensora/utils/utils.py:385-491]()

---

# Page: Hardware Support

# Hardware Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/Report-v1.3.0.md](docs/Report-v1.3.0.md)
- [opensora/__init__.py](opensora/__init__.py)
- [opensora/sample/pipeline_inpaint.py](opensora/sample/pipeline_inpaint.py)
- [opensora/utils/mask_utils.py](opensora/utils/mask_utils.py)
- [opensora/utils/sample_utils.py](opensora/utils/sample_utils.py)
- [opensora/utils/utils.py](opensora/utils/utils.py)
- [scripts/text_condition/gpu/sample_inpaint_v1_3.sh](scripts/text_condition/gpu/sample_inpaint_v1_3.sh)
- [scripts/text_condition/npu/sample_inpaint_v1_3.sh](scripts/text_condition/npu/sample_inpaint_v1_3.sh)

</details>



This document details the hardware support features in Open-Sora-Plan, covering GPU and NPU configurations, distributed training capabilities, memory optimization techniques, and hardware-specific adaptations. For information about project configuration and dependencies, see [Project Configuration](#8.1), and for training utility functions, see [Training Utilities](#8.2).

## Supported Hardware Platforms

Open-Sora-Plan provides support for two primary hardware acceleration platforms:

### GPU Support

The system has comprehensive support for NVIDIA GPUs with CUDA acceleration, allowing both single and multi-GPU configurations for training and inference.

```mermaid
graph TD
    subgraph "CUDA_Support"
        cuda_init["init_gpu_env()"]
        cuda_setup["setup_distributed()"]
        cuda_device["torch.cuda.set_device()"]
        nccl["NCCL Backend"]
        sp_init["initialize_sequence_parallel_state()"]
    end
    
    cuda_init --> cuda_device
    cuda_init --> cuda_setup
    cuda_setup --> nccl
    cuda_init --> sp_init
```

The GPU support implementation includes specialized functions for initializing CUDA devices, setting up distributed training environments, and enabling sequence parallelism for efficient processing of video frames.

Sources: [opensora/utils/sample_utils.py:166-178](), [opensora/utils/utils.py:311-345]()

### NPU Support

Open-Sora-Plan also supports Huawei Neural Processing Units (NPUs), providing an alternative hardware platform for training and inference. The NPU support is implemented through the `torch_npu` package and includes custom configurations for NPU-specific optimizations.

```mermaid
graph TD
    subgraph "NPU_Support"
        npu_init["init_npu_env()"]
        torch_npu["torch_npu.npu.set_device()"]
        hccl["HCCL Backend"]
        npu_power["get_npu_power()"]
        monitor["monitor_npu_power()"]
        wandb_log["wandb.log()"]
    end
    
    npu_init --> torch_npu
    npu_init --> hccl
    npu_power --> monitor
    monitor --> wandb_log
```

NPU support includes specialized functions for device initialization, power monitoring, and performance logging. The system can track NPU power consumption and log it to wandb for analysis.

Sources: [opensora/utils/sample_utils.py:180-192](), [opensora/utils/utils.py:240-265]()

## Conditional Hardware Detection

The system includes graceful handling of hardware availability, allowing it to adapt based on the presence of specific hardware platforms:

```mermaid
flowchart TD
    start["import torch"]
    check_npu{"try: import torch_npu"}
    gpu_fallback["From utils.parallel_states import\n get_sequence_parallel_state, nccl_info"]
    npu_support["From acceleration.parallel_states import\n get_sequence_parallel_state, hccl_info"]
    
    start --> check_npu
    check_npu -->|Success| npu_support
    check_npu -->|Failure| gpu_fallback
```

Throughout the codebase, conditional imports are used to detect hardware availability and select the appropriate implementations. This allows the same codebase to run efficiently on different hardware platforms without modification.

Sources: [opensora/sample/pipeline_inpaint.py:33-40](), [opensora/utils/sample_utils.py:20-28](), [opensora/utils/mask_utils.py:8-14]()

## Hardware Initialization and Configuration

### GPU Environment Setup

GPU initialization is handled by the `init_gpu_env` function, which configures the environment for distributed GPU training:

```python
def init_gpu_env(args):
    local_rank = int(os.getenv('RANK', 0))
    world_size = int(os.getenv('WORLD_SIZE', 1))
    args.local_rank = local_rank
    args.world_size = world_size
    torch.cuda.set_device(local_rank)
    dist.init_process_group(
        backend='nccl', init_method='env://', 
        world_size=world_size, rank=local_rank
        )
    if args.sp:
        initialize_sequence_parallel_state(world_size)
    return args
```

This function:
1. Retrieves the local rank and world size from environment variables
2. Sets the active CUDA device based on local rank
3. Initializes the distributed process group with NCCL backend
4. Optionally enables sequence parallelism

Sources: [opensora/utils/sample_utils.py:166-178]()

### NPU Environment Setup

NPU initialization follows a similar pattern but uses NPU-specific APIs:

```python
def init_npu_env(args):
    local_rank = int(os.getenv('RANK', 0))
    world_size = int(os.getenv('WORLD_SIZE', 1))
    args.local_rank = local_rank
    args.world_size = world_size
    torch_npu.npu.set_device(local_rank)
    dist.init_process_group(
        backend='hccl', init_method='env://', 
        world_size=world_size, rank=local_rank
        )
    if args.sp:
        initialize_sequence_parallel_state(world_size)
    return args
```

The key differences include the use of `torch_npu.npu.set_device()` instead of `torch.cuda.set_device()` and the 'hccl' backend instead of 'nccl' for distributed communication.

Sources: [opensora/utils/sample_utils.py:180-192]()

## Distributed Training Strategies

Open-Sora-Plan supports multiple distributed training strategies to maximize hardware utilization and enable efficient processing of large video models.

### Distributed Data Parallel (DDP)

The system uses PyTorch's distributed data parallel for efficient multi-device training:

```mermaid
graph TD
    subgraph "Distributed_Data_Parallel"
        setup["setup_distributed()"]
        slurm["SLURM Environment Detection"]
        launch["torch.distributed.launch Detection"]
        init_pg["dist.init_process_group()"]
    end
    
    setup --> slurm
    setup --> launch
    slurm --> init_pg
    launch --> init_pg
```

The `setup_distributed` function detects the environment (SLURM or direct launch) and configures the distributed process group accordingly. It handles important parameters like rank, world size, master address, and port configuration.

Sources: [opensora/utils/utils.py:311-345]()

### Sequence Parallelism

For video generation, sequence parallelism is crucial for distributing frame processing across devices:

```mermaid
flowchart TD
    check_sp{"get_sequence_parallel_state()"}
    use_world_size["world_size = hccl_info.world_size\n or nccl_info.world_size"]
    adjust_frames["num_frames = (num_frames + world_size - 1) // world_size"]
    normal_frames["num_frames = num_frames"]
    
    prepare["prepare_latents()"]
    
    check_sp -->|True| use_world_size
    check_sp -->|False| normal_frames
    use_world_size --> adjust_frames
    adjust_frames --> prepare
    normal_frames --> prepare
```

When sequence parallelism is enabled, each device processes a subset of the video frames. This involves:
1. Dividing the frames among devices
2. Generating latents for only the assigned frames
3. Gathering results from all devices
4. Reassembling the complete video

Sources: [opensora/sample/pipeline_inpaint.py:453-457](), [opensora/sample/pipeline_inpaint.py:505-515](), [opensora/sample/pipeline_inpaint.py:550-552](), [opensora/sample/pipeline_inpaint.py:594-607]()

## Memory Optimization Techniques

The system implements several memory optimization techniques to handle the large memory requirements of video generation:

### Tiling Mechanisms

Tiling processes large videos in smaller chunks to reduce peak memory usage:

```python
if args.enable_tiling:
    vae.vae.enable_tiling()
```

This is particularly important for the VAE component, which can be memory-intensive during encoding and decoding of high-resolution videos.

Sources: [opensora/utils/sample_utils.py:90](), [opensora/utils/sample_utils.py:152-159]()

### Mixed Precision Training

The system supports different precision modes to balance performance and memory usage:

```python
def get_precision(args):
    if args.mixed_precision == "bf16":
        dtype = torch.bfloat16
    elif args.mixed_precision == "fp16":
        dtype = torch.float16
    else:
        dtype = torch.float32
    return dtype
```

Lower precision formats like BF16 and FP16 reduce memory usage and can improve performance on hardware with specialized support for these formats.

Sources: [opensora/utils/utils.py:188-195]()

### Gradient Checkpointing

Gradient checkpointing trades computation for memory by recomputing intermediate activations during the backward pass instead of storing them:

```python
if args.gradient_checkpointing:
    root_dir += '-Gc'
```

When enabled, this feature is reflected in the experiment directory name for tracking purposes.

Sources: [opensora/utils/utils.py:181-182]()

### CPU Offloading

For extremely memory-constrained scenarios, the system supports CPU offloading:

```python
if args.save_memory:
    print('enable_model_cpu_offload AND enable_sequential_cpu_offload AND enable_tiling')
    pipeline.enable_model_cpu_offload()
    pipeline.enable_sequential_cpu_offload()
    vae.vae.enable_tiling()
    vae.vae.t_chunk_enc = 8
    vae.vae.t_chunk_dec = vae.vae.t_chunk_enc // 2
```

This technique moves model components to CPU when they're not in active use, significantly reducing GPU memory requirements at the cost of some performance loss.

Sources: [opensora/utils/sample_utils.py:152-159]()

## Hardware-Specific Adaptations

The codebase includes several adaptations to optimize performance on specific hardware platforms:

### NPU Power Monitoring

For NPU deployments, the system can monitor power consumption:

```python
def get_npu_power():
    result = subprocess.run(["npu-smi", "info"], stdout=subprocess.PIPE, text=True)
    power_data = {}
    npu_id = None

    # Parse npu-smi output
    for line in result.stdout.splitlines():
        if line.startswith("| NPU"):
            npu_id = 0  # Start new NPU record
        elif line.startswith("|") and npu_id is not None:
            parts = line.split("|")
            if len(parts) > 4:
                power = parts[4].strip().split()[0]  # Extract Power(W)
                power_data[f"NPU_{npu_id}_Power_W"] = float(power)
                npu_id += 1

    return power_data

def monitor_npu_power():
    while wandb.run is not None:
        power_data = get_npu_power()
        wandb.log(power_data)  # Log NPU power data to wandb
        time.sleep(10)  # Collect data every 10 seconds
```

This information can be logged to Weights & Biases for real-time monitoring and analysis.

Sources: [opensora/utils/utils.py:240-265]()

### Hardware-Specific Tensor Operations

The system includes adaptations for tensor operations on different hardware platforms:

```python
def __call__(self, mask):
    B, C, T, H, W = mask.shape
    new_H, new_W = H // self.ae_stride_h, W // self.ae_stride_w
    mask = rearrange(mask, 'b c t h w -> (b c t) 1 h w')
    if torch_npu is not None:
        dtype = mask.dtype
        mask = mask.to(dtype=torch.float32)
        mask = F.interpolate(mask, size=(new_H, new_W), mode='bilinear')
        mask = mask.to(dtype)
    else:
        mask = F.interpolate(mask, size=(new_H, new_W), mode='bilinear')
    mask = rearrange(mask, '(b c t) 1 h w -> b c t h w', t=T, b=B)
    # ...
```

In this example, NPU hardware requires a specific conversion to float32 before interpolation, which is not necessary on GPU hardware.

Sources: [opensora/utils/mask_utils.py:178-185]()

## Example Usage for Different Hardware Platforms

Open-Sora-Plan provides example scripts for both GPU and NPU platforms:

### GPU Inference Example

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3,4,5,6,7 torchrun --nnodes=1 --nproc_per_node 8 --master_port 29513 \
    -m opensora.sample.sample \
    --model_type "inpaint" \
    --model_path model_path \
    --version v1_3 \
    --num_frames 93 \
    --height 352 \
    --width 640 \
    --max_hxw 236544 \
    --crop_for_hw \
    # ...more parameters...
```

This command uses `CUDA_VISIBLE_DEVICES` to select GPUs and `torchrun` for distributed execution.

Sources: [scripts/text_condition/gpu/sample_inpaint_v1_3.sh:2-28]()

### NPU Inference Example

```bash
export TASK_QUEUE_ENABLE=0
torchrun --nnodes=1 --nproc_per_node 8 --master_port 29522 \
    -m opensora.sample.sample \
    --model_type "inpaint" \
    --model_path model_path \
    --version v1_3 \
    --num_frames 93 \
    --crop_for_hw \
    --height 352 \
    --width 640 \
    # ...more parameters...
```

For NPU deployment, the script sets `TASK_QUEUE_ENABLE=0` and uses slightly different parameter ordering, but otherwise follows a similar structure to the GPU example.

Sources: [scripts/text_condition/npu/sample_inpaint_v1_3.sh:2-32]()

## Hardware Integration Flow

The overall hardware integration flow in Open-Sora-Plan follows this pattern:

```mermaid
flowchart TD
    start["Entry Point"]
    hardware_check{"Check Available\nHardware"}
    
    subgraph "GPU_Path"
        gpu_init["init_gpu_env()"]
        cuda_device["torch.cuda.set_device()"]
        nccl["NCCL Backend"]
    end
    
    subgraph "NPU_Path"
        npu_init["init_npu_env()"]
        npu_device["torch_npu.npu.set_device()"]
        hccl["HCCL Backend"]
        npu_power["NPU Power Monitoring"]
    end
    
    prepare["prepare_pipeline()"]
    sp_check{"Sequence Parallelism\nEnabled?"}
    sp_init["initialize_sequence_parallel_state()"]
    no_sp["Standard Pipeline"]
    
    run["run_model_and_save_samples()"]
    
    start --> hardware_check
    hardware_check -->|GPU Available| gpu_init
    hardware_check -->|NPU Available| npu_init
    
    gpu_init --> cuda_device
    cuda_device --> nccl
    npu_init --> npu_device
    npu_device --> hccl
    npu_device --> npu_power
    
    nccl --> sp_check
    hccl --> sp_check
    
    sp_check -->|Yes| sp_init
    sp_check -->|No| no_sp
    sp_init --> prepare
    no_sp --> prepare
    
    prepare --> run
```

This diagram illustrates how the system detects available hardware, initializes the appropriate environment, configures distributed training strategies, and prepares the model pipeline accordingly.

Sources: [opensora/utils/sample_utils.py:166-192](), [opensora/utils/sample_utils.py:82-164](), [opensora/utils/sample_utils.py:417-441]()

## Memory Management and Hardware Optimization

The system implements a comprehensive approach to memory management across hardware platforms:

```mermaid
flowchart TD
    subgraph "Memory_Optimization_Techniques"
        tiling["Enable Tiling\nvae.vae.enable_tiling()"]
        precision["Mixed Precision\nget_precision()"]
        checkpointing["Gradient Checkpointing"]
        offload["CPU Offloading\npipeline.enable_model_cpu_offload()"]
    end
    
    subgraph "Hardware_Specific_Optimizations"
        compile["Model Compilation\npipeline.transformer = torch.compile()"]
        chunk["Chunk Processing\nvae.vae.t_chunk_enc/dec"]
        sp["Sequence Parallelism"]
        ddp["Distributed Data Parallel"]
    end
    
    memory_req{"Memory\nRequirements"}
    hw_type{"Hardware\nType"}
    
    memory_req -->|High| tiling
    memory_req -->|High| precision
    memory_req -->|Very High| checkpointing
    memory_req -->|Extreme| offload
    
    hw_type -->|GPU| compile
    hw_type -->|NPU| chunk
    hw_type -->|Multi-Device| sp
    hw_type -->|Multi-Device| ddp
    
    tiling --> compile
    precision --> compile
    checkpointing --> sp
    offload --> chunk
    
    compile --> run["Run Inference/Training"]
    chunk --> run
    sp --> run
    ddp --> run
```

This diagram shows how different memory optimization techniques are applied based on memory requirements and hardware types, and how they interact to optimize overall system performance.

Sources: [opensora/utils/sample_utils.py:82-164](), [opensora/utils/utils.py:188-195](), [opensora/utils/utils.py:311-345]()