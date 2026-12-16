# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/preprint/MagicAnimate.pdf](assets/preprint/MagicAnimate.pdf)
- [assets/teaser/t2.gif](assets/teaser/t2.gif)
- [assets/teaser/t4.gif](assets/teaser/t4.gif)

</details>



MagicAnimate is a diffusion-based system for human image animation that enables users to generate temporally consistent animations by combining a source image with motion sequences derived from driving videos. The system leverages a specialized architecture built on top of Stable Diffusion v1.5, incorporating appearance encoding, motion control through DensePose, and temporal attention mechanisms to ensure coherent animations.

This page provides a high-level overview of the MagicAnimate system architecture and its key components. For details on installation, see [Installation](#2), and for usage instructions, see [Usage](#3).

Sources: [README.md:1-45]()

## System Architecture

MagicAnimate is built on a multi-component architecture that extends Stable Diffusion with specialized modules for human animation. The system follows a pipeline approach, processing source images and driving videos through several stages to generate animated output.

### High-Level Architecture Diagram

```mermaid
flowchart TD
    subgraph "User Interfaces"
        CLI["Command Line Interface"]
        WebUI["Web Interface (Gradio)"]
    end
    
    subgraph "Core Pipeline"
        AP["AnimationPipeline"]
        APE["AppearanceEncoderModel"]
        MM["MotionModule"]
    end
    
    subgraph "Base Models"
        SD["StableDiffusion"]
        VAE["VAEModel"]
        DP["DensePoseModel"]
    end
    
    subgraph "Inputs"
        SRC["Source Image"]
        DRV["Driving Video (DensePose)"]
    end
    
    subgraph "Outputs"
        ANI["Animation Results"]
    end
    
    CLI --> AP
    WebUI --> AP
    
    SRC --> APE
    DRV --> DP
    
    APE --> AP
    DP --> AP
    MM --> AP
    SD --> AP
    VAE --> AP
    
    AP --> ANI
```

Sources: [README.md:45-81]()

## Animation Pipeline

The animation pipeline is the core process that transforms source images and driving videos into animations. It integrates multiple models and processing steps to achieve temporally consistent human animation.

### Data Flow Diagram

```mermaid
flowchart LR
    subgraph "Inputs"
        SRC["Source Image"]
        DRV["DensePose Sequence"]
    end

    subgraph "Processing"
        AE["Appearance Encoder"]
        DP["DensePose ControlNet"]
        UNet["UNet with Temporal Attention"]
        VAE_DEC["VAE Decoder"]
    end

    subgraph "Outputs"
        ANI["Animation Frames"]
    end

    SRC --> AE
    DRV --> DP
    
    AE --> |"Appearance Features"| UNet
    DP --> |"Motion Control"| UNet
    
    UNet --> |"Latent Representation"| VAE_DEC
    VAE_DEC --> ANI
```

The animation process follows these key steps:

1. The source image is processed by the Appearance Encoder to extract appearance features
2. The driving video frames are processed through DensePose to extract motion information
3. The UNet model, enhanced with temporal attention mechanisms, combines appearance and motion data
4. The resulting latent representation is decoded by the VAE to produce animation frames
5. The frames are assembled into a temporally consistent animation

Sources: [README.md:96-120]()

## Key Components

MagicAnimate consists of several specialized components, each with a specific role in the animation process.

### Models and Their Functions

| Component | Function | Code Location |
|-----------|----------|---------------|
| Appearance Encoder | Extracts appearance features from source images | pretrained_models/MagicAnimate/appearance_encoder |
| DensePose ControlNet | Provides structural guidance based on human pose | pretrained_models/MagicAnimate/densepose_controlnet |
| Temporal Attention Module | Ensures consistency between frames | pretrained_models/MagicAnimate/temporal_attention |
| Stable Diffusion v1.5 | Provides the base diffusion model | pretrained_models/stable-diffusion-v1-5 |
| VAE | Handles encoding/decoding between pixel and latent space | pretrained_models/sd-vae-ft-mse |

### Component Architecture Diagram

```mermaid
flowchart TD
    subgraph "AnimationPipeline"
        direction LR
        AP["AnimationPipeline Class"]
        AE["AppearanceEncoder"]
        DP["DensePoseControlNet"]
        TA["TemporalAttention"]
        SD["StableDiffusion"]
        VAE["VAEModel"]
    end
    
    AP --> AE
    AP --> DP
    AP --> TA
    AP --> SD
    AP --> VAE
    
    AE --> |"Encodes appearance"| SD
    DP --> |"Provides pose control"| SD
    TA --> |"Ensures temporal consistency"| SD
    SD --> |"Generates latents"| VAE
    VAE --> |"Decodes to pixels"| OUT["Animation Output"]
```

Sources: [README.md:55-80]()

## Interfaces and Usage Options

MagicAnimate provides multiple interfaces for different usage scenarios, including both command line and web-based options.

### Interface Options

```mermaid
flowchart TD
    subgraph "User Interfaces"
        direction LR
        CLI["Command Line Interface"]
        WebUI["Web Interface (Gradio)"]
    end
    
    subgraph "CLI Options"
        SINGLE["Single GPU (animate.sh)"]
        MULTI["Multi GPU (animate_dist.sh)"]
    end
    
    subgraph "Web Options"
        GSINGLE["Single GPU (gradio_animate.py)"]
        GMULTI["Multi GPU (gradio_animate_dist.py)"]
    end
    
    CLI --> SINGLE
    CLI --> MULTI
    WebUI --> GSINGLE
    WebUI --> GMULTI
    
    SINGLE --> |"Processes one source/motion pair"| OUT1["Animation Output"]
    MULTI --> |"Distributed processing"| OUT2["Animation Output"]
    GSINGLE --> |"Interactive web interface"| OUT3["Animation Output"]
    GMULTI --> |"Scalable web interface"| OUT4["Animation Output"]
```

### Usage Methods

1. **Command Line Interface**:
   - Single GPU: `bash scripts/animate.sh`
   - Multiple GPUs: `bash scripts/animate_dist.sh`

2. **Gradio Web Interface**:
   - Single GPU: `python3 -m demo.gradio_animate`
   - Multiple GPUs: `python3 -m demo.gradio_animate_dist`

Sources: [README.md:96-120]()

## Input Requirements

MagicAnimate requires two primary types of input:

1. **Source Images**:
   - Human images that provide the appearance information
   - Used to determine how the animated subject will look

2. **Driving Videos**:
   - Motion sequences preprocessed as DensePose data
   - Define how the subject will move in the animation

The system includes example inputs in the repository for testing and demonstration purposes.

Sources: [README.md:45-50]()

## Model Setup

MagicAnimate requires several pretrained models to function:

1. Base models:
   - Stable Diffusion v1.5 from HuggingFace
   - MSE-finetuned VAE

2. MagicAnimate specific checkpoints:
   - Appearance Encoder
   - DensePose ControlNet
   - Temporal Attention module

These models must be placed in the specific directory structure as outlined in the README for the system to function properly.

Sources: [README.md:46-81]()

## Technical Implementation Details

The core animation functionality is implemented through a diffusion-based approach with specialized components for human animation:

1. **Diffusion Process**:
   - Based on Stable Diffusion v1.5
   - Customized to handle human animation constraints

2. **Appearance Encoding**:
   - Captures the visual features from the source image
   - Maintains the identity and appearance characteristics of the subject

3. **Motion Control**:
   - Uses DensePose data to guide the animation
   - Ensures the generated animation follows the motion of the driving video

4. **Temporal Consistency**:
   - Specialized attention mechanism ensures coherence between frames
   - Prevents flickering and inconsistencies in the animated output

The system effectively decomposes the complex task of human image animation into specialized sub-tasks, each handled by a dedicated component. This architecture enables high-quality, temporally consistent animations while maintaining the appearance characteristics of the source image.

Sources: [README.md:1-45]()

## System Requirements

MagicAnimate has the following system requirements:

- Python 3.8 or higher
- CUDA 11.3 or higher
- ffmpeg for video processing
- Appropriate GPU with sufficient VRAM for inference

For distributed processing with multiple GPUs, additional VRAM and proper CUDA setup are required.

Sources: [README.md:83-94]()

## References and Attribution

MagicAnimate was developed by researchers from the National University of Singapore and ByteDance. When using MagicAnimate, proper citation should be provided as specified in the repository.

For more details about licensing and attribution, see [License and Attribution](#7.2).

Sources: [README.md:122-134]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



This document outlines the major capabilities and features of MagicAnimate, a diffusion-based system for human image animation. For information about the overall system architecture, see [System Architecture](#1.2).

## Core Animation Capabilities

MagicAnimate provides the following fundamental capabilities:

1. **Temporally Consistent Animation**: Generates smooth, coherent animations with frame-to-frame consistency.
2. **Appearance Preservation**: Faithfully maintains the visual characteristics of the source image throughout the animation.
3. **Motion Transfer**: Applies realistic motion from a driving video to a static source image.
4. **Multi-Subject Support**: Handles animations with multiple human subjects in a scene.

```mermaid
flowchart LR
    subgraph "Input"
        SI["Source Image<br>(Appearance)"]
        DV["Driving Video<br>(Motion)"]
    end
    
    subgraph "MagicAnimate System"
        AP["Animation<br>Pipeline"]
    end
    
    subgraph "Output"
        A["Temporally<br>Consistent<br>Animation"]
    end
    
    SI --> AP
    DV --> AP
    AP --> A
```

Sources: [README.md:3-40](), [configs/prompts/animation.yaml:17-29]()

## Technical Components

### Diffusion Model Architecture

MagicAnimate builds upon Stable Diffusion v1.5 with specialized components:

1. **Appearance Encoder**: Captures and preserves the visual characteristics of the source image.
2. **DensePose ControlNet**: Provides structural guidance based on human pose information from the driving video.
3. **Temporal Attention Module**: Ensures consistency between frames in the generated animation.
4. **MSE-finetuned VAE**: Optimized for high-quality image encoding and decoding.

```mermaid
flowchart TD
    subgraph "Base Models"
        SD["StableDiffusion v1.5"]
        VAE["MSE-finetuned VAE"]
    end
    
    subgraph "MagicAnimate Components"
        AE["Appearance Encoder"]
        DP["DensePose ControlNet"]
        TA["Temporal Attention"]
    end
    
    subgraph "Animation Process"
        SI["Source Image"] --> AEP["Appearance Encoding"]
        DV["Driving Video"] --> MC["Motion Control"]
        
        AEP --> FB["Fusion Blocks (midup)"]
        MC --> FB
        
        FB --> DF["Diffusion Process"]
        TA --> DF
        
        DF --> LR["Latent Representation"]
        LR --> D["Decoder"]
        D --> A["Animation"]
    end
    
    AE --> AEP
    DP --> MC
    SD --> DF
    VAE --> D
```

Sources: [README.md:46-81](), [configs/prompts/animation.yaml:1-11]()

### Fusion Mechanism

The system uses a fusion blocks approach (configured as "midup") to effectively combine:

- Source image appearance information
- Motion control signals from DensePose
- Temporal consistency information

This fusion approach enables the model to maintain appearance fidelity while incorporating motion guidance.

Sources: [configs/prompts/animation.yaml:11]()

## User Interface Options

MagicAnimate provides two primary interfaces for animation generation:

1. **Command-Line Interface (CLI)**:
   - Single GPU script: `scripts/animate.sh`
   - Multi-GPU script: `scripts/animate_dist.sh`
   - Suitable for batch processing and automation

2. **Gradio Web Interface**:
   - Single GPU implementation: `demo/gradio_animate.py`
   - Multi-GPU implementation: `demo/gradio_animate_dist.py`
   - Interactive visual interface with real-time feedback

```mermaid
graph TD
    subgraph "User Interface Options"
        CLI["Command Line Interface"]
        Web["Web Interface (Gradio)"]
    end
    
    subgraph "Execution Modes"
        Single["Single GPU Mode"]
        Multi["Multi-GPU Mode"]
    end
    
    CLI --> Single
    CLI --> Multi
    Web --> Single
    Web --> Multi
    
    Single --> AnimationPipeline["AnimationPipeline"]
    Multi --> AnimationPipeline
```

Sources: [README.md:96-120]()

## Performance Features

### Multi-GPU Support

MagicAnimate provides specialized implementations for different hardware configurations:

1. **Single GPU Processing**: Standard implementation for most users with a single GPU.
2. **Multi-GPU Distributed Processing**: Parallelized implementation that distributes the workload across multiple GPUs for faster generation.

For detailed information on utilizing multiple GPUs, see [Multi-GPU Execution](#7.1).

Sources: [README.md:97-104](), [README.md:111-119]()

## Customization Options

### Configurable Generation Parameters

MagicAnimate offers extensive customization through configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `seed` | Random seed for reproducibility | [1] |
| `steps` | Number of diffusion steps | 25 |
| `guidance_scale` | Controls adherence to conditioning | 7.5 |
| `size` | Output resolution | 512 |
| `L` | Animation sequence length | 16 |
| `fusion_blocks` | Fusion mechanism type | "midup" |

Additional parameters allow control over video processing, including clip length, offset, and whether to save individual frames.

Sources: [configs/prompts/animation.yaml:11-40]()

## Integration Features

### Model Management

MagicAnimate uses a modular approach to model management:

- Pre-trained models are loaded from specified paths in the configuration
- The system supports custom model paths for each component
- Models are organized in a structured directory hierarchy

This approach allows for easy updates or replacements of individual components.

```mermaid
graph TD
    subgraph "Model Directory Structure"
        ROOT["magic-animate/"] --> PM["pretrained_models/"]
        PM --> MA["MagicAnimate/"]
        PM --> VAE["sd-vae-ft-mse/"]
        PM --> SD["stable-diffusion-v1-5/"]
        
        MA --> AE["appearance_encoder/"]
        MA --> DP["densepose_controlnet/"]
        MA --> TA["temporal_attention/"]
        
        AE --> AEM["diffusion_pytorch_model.safetensors"]
        AE --> AEC["config.json"]
        
        DP --> DPM["diffusion_pytorch_model.safetensors"]
        DP --> DPC["config.json"]
        
        TA --> TAC["temporal_attention.ckpt"]
    end
```

Sources: [README.md:54-80](), [configs/prompts/animation.yaml:1-7]()

## Input Flexibility

### Support for Various Source Images and Motion Sources

MagicAnimate supports a variety of input combinations:

- Multiple source image types, including photos, artwork, and AI-generated images
- Different motion sources through DensePose representation
- Batch processing of multiple source-motion pairs

Sources: [configs/prompts/animation.yaml:17-28]()

These key features collectively enable MagicAnimate to produce high-quality human animations while maintaining appearance fidelity and temporal consistency, all with a flexible and accessible interface.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/inference/inference.yaml](configs/inference/inference.yaml)
- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



This document provides a comprehensive overview of the MagicAnimate system architecture, explaining how the different components interact to generate temporally consistent human animations from a source image and motion sequence. For information about installation and setup, see [Installation](#2), and for detailed usage instructions, see [Usage](#3).

## High-Level Architecture

MagicAnimate combines a diffusion-based generative foundation with specialized components to create high-quality human animations. The system is designed with a modular architecture that separates appearance encoding, motion control, and temporal consistency.

```mermaid
graph TD
    subgraph "Core Components"
        AP["AnimationPipeline"]
        AE["AppearanceEncoder"]
        DC["DensePoseControlNet"]
        TM["TemporalAttentionModule"]
        SD["StableDiffusionModel"]
        VAE["MSE-fineTuned VAE"]
    end
    
    subgraph "Input Processing"
        SI["Source Image"] --> AE
        DV["DensePose Video"] --> DC
    end
    
    subgraph "Generation Process"
        AE --> |"Appearance Features"| AP
        DC --> |"Structural Guidance"| AP
        TM --> |"Temporal Consistency"| AP
        SD --> |"Diffusion Foundation"| AP
        VAE --> |"Latent Encoding/Decoding"| AP
    end
    
    AP --> Output["Animation Result"]
```

Sources: README.md, configs/prompts/animation.yaml

## Component Organization

The system is organized into several logical layers, each with specific responsibilities:

1. **Pretrained Model Layer**: Contains foundation models that provide the generative capabilities
2. **Custom Component Layer**: Specialized modules developed for the animation task
3. **Pipeline Layer**: Coordinates the animation generation process
4. **Interface Layer**: Provides user access through command-line and web interfaces
5. **Configuration Layer**: Controls system behavior through YAML files

```mermaid
flowchart TD
    subgraph "Interface Layer"
        CLI["Command Line Interface"]
        WEB["Gradio Web Interface"]
    end
    
    subgraph "Pipeline Layer"
        AP["AnimationPipeline"]
    end
    
    subgraph "Custom Component Layer"
        AE["AppearanceEncoder"]
        CN["DensePoseControlNet"]
        TM["TemporalAttentionModule"]
    end
    
    subgraph "Pretrained Model Layer"
        SD["StableDiffusion v1.5"]
        VAE["MSE-fineTuned VAE"]
    end
    
    subgraph "Configuration Layer"
        AC["animation.yaml"]
        IC["inference.yaml"]
    end
    
    CLI --> AP
    WEB --> AP
    
    AP --> AE
    AP --> CN
    AP --> TM
    AP --> SD
    AP --> VAE
    
    AC --> AP
    IC --> AP
```

Sources: README.md:46-81, configs/prompts/animation.yaml

## Directory Structure

The codebase follows a structured organization for models, with specific paths expected for each component:

```
magic-animate/
├── pretrained_models/
│   ├── MagicAnimate/
│   │   ├── appearance_encoder/
│   │   ├── densepose_controlnet/
│   │   └── temporal_attention/
│   ├── sd-vae-ft-mse/
│   └── stable-diffusion-v1-5/
├── configs/
│   ├── prompts/
│   │   └── animation.yaml
│   └── inference/
│       └── inference.yaml
└── inputs/
    └── applications/
        ├── source_image/
        └── driving/densepose/
```

Sources: README.md:54-80, configs/prompts/animation.yaml:17-28

## Data Flow Architecture

The data flows through the system in a structured sequence, with each component contributing specific elements to the animation process:

```mermaid
flowchart LR
    SI["Source Image"] --> AE["AppearanceEncoder"]
    DV["DensePose Video"] --> CN["DensePoseControlNet"]
    
    AE --> |"Identity Features"| DP["DiffusionProcess"]
    CN --> |"Pose Guidance"| DP
    
    SD["StableDiffusion"] --> DP
    TM["TemporalAttention"] --> |"Frame Consistency"| DP
    
    DP --> LR["Latent Representations"]
    LR --> VD["VAE Decoder"]
    VD --> AN["Animation Frames"]
```

Sources: configs/prompts/animation.yaml

## Execution Options

MagicAnimate provides multiple execution paths to accommodate different user needs:

### Single-GPU vs Multi-GPU Architecture

```mermaid
graph TD
    subgraph "User Entry Points"
        CLI_S["animate.sh<br>(Single GPU)"]
        CLI_M["animate_dist.sh<br>(Multi GPU)"]
        GRAD_S["gradio_animate.py<br>(Single GPU)"]
        GRAD_M["gradio_animate_dist.py<br>(Multi GPU)"]
    end
    
    subgraph "Execution Modes"
        SG["SingleGPUExecution"]
        MG["MultiGPUDistributedExecution"]
    end
    
    CLI_S --> SG
    GRAD_S --> SG
    CLI_M --> MG
    GRAD_M --> MG
    
    SG --> AP["AnimationPipeline"]
    MG --> AP
```

Sources: README.md:97-120

## Configuration System

MagicAnimate uses YAML configuration files to control the animation process:

### Model Configuration

The system is configured primarily through `animation.yaml`, which specifies paths to pretrained models and defines animation parameters:

| Configuration Parameter | Purpose |
|------------------------|---------|
| `pretrained_model_path` | Path to Stable Diffusion v1.5 |
| `pretrained_vae_path` | Path to MSE-finetuned VAE |
| `pretrained_controlnet_path` | Path to DensePose ControlNet |
| `pretrained_appearance_encoder_path` | Path to Appearance Encoder |
| `motion_module` | Path to Temporal Attention module |
| `fusion_blocks` | Fusion strategy ("midup") |
| `steps` | Number of diffusion steps |
| `guidance_scale` | Classifier-free guidance scale |

Sources: configs/prompts/animation.yaml:1-15

### Inference Configuration

Technical details of diffusion and temporal modeling are controlled by `inference.yaml`:

```mermaid
graph TD
    subgraph "inference.yaml Configuration"
        UNET["UNet Configuration"]
        NS["Noise Scheduler"]
        TM["Temporal Module Settings"]
    end
    
    subgraph "Temporal Module Details"
        TM --> TH["8 Attention Heads"]
        TM --> TB["Transformer Blocks"]
        TM --> TPE["Temporal Position Encoding"]
        TM --> RES["Applied at Resolutions: 1,2,4,8"]
    end
    
    subgraph "Noise Scheduler Parameters"
        NS --> BS["beta_start: 0.00085"]
        NS --> BE["beta_end: 0.012"]
        NS --> BSC["beta_schedule: linear"]
    end
```

Sources: configs/inference/inference.yaml

## Architectural Integration Points

The MagicAnimate system integrates components through several key mechanisms:

1. **Feature Fusion**: The "midup" fusion strategy combines appearance features with motion guidance in the middle and upsampling blocks of the UNet.

2. **Temporal Attention**: Applied at multiple resolutions (1, 2, 4, 8) to maintain consistency between frames.

3. **Motion Control**: DensePose representation provides structural guidance for human poses.

```mermaid
flowchart TD
    subgraph "Core Integration Points"
        FB["FusionBlocks (midup)"]
        TA["TemporalAttention"]
        DP["DiffusionProcess"]
    end
    
    AE["AppearanceEncoder"] --> FB
    CN["DensePoseControlNet"] --> FB
    
    FB --> DP
    TA --> DP
    
    DP --> OUT["Animation Output"]
```

Sources: configs/prompts/animation.yaml:11, configs/inference/inference.yaml:3-21

## System Workflow

The complete workflow of the MagicAnimate system follows these sequential steps:

1. **Input Processing**:
   - Source image is processed by the Appearance Encoder
   - DensePose video is processed by the ControlNet

2. **Feature Integration**:
   - Appearance features and motion guidance are combined in fusion blocks

3. **Temporal Modeling**:
   - Temporal attention is applied to ensure frame consistency

4. **Diffusion Process**:
   - The diffusion model generates the animation frames in latent space

5. **Decoding**:
   - The VAE decoder converts latent representations to final animation frames

This architecture enables MagicAnimate to generate high-quality, temporally consistent animations while maintaining the appearance characteristics of the source image.

Sources: configs/prompts/animation.yaml, configs/inference/inference.yaml, README.md

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [environment.yaml](environment.yaml)

</details>



This page documents the complete installation process for MagicAnimate, including environment setup, dependencies, and model preparation. For information about using the system after installation, see [Usage](#3).

## System Requirements

Before installing MagicAnimate, ensure your system meets these prerequisites:

| Requirement | Minimum Specification |
|-------------|------------------------|
| Python      | 3.8 or higher          |
| CUDA        | 11.3 or higher         |
| GPU         | NVIDIA GPU with sufficient VRAM (8GB+ recommended) |
| Other       | ffmpeg (for video processing) |

Sources: [README.md:84-84]()

## Installation Process Diagram

The following diagram illustrates the MagicAnimate installation workflow:

```mermaid
flowchart TD
    CheckPrereq["Check Prerequisites"] --> CloneRepo["Clone Repository"]
    CloneRepo --> ChooseMethod{"Choose Installation Method"}
    ChooseMethod -->|"Using environment.yaml"| CondaInstall["Create Conda Environment"]
    ChooseMethod -->|"Using requirements.txt"| PipInstall["Install with pip"]
    CondaInstall --> ActivateEnv["Activate manimate Environment"]
    PipInstall --> DownloadModels["Download Pretrained Models"]
    ActivateEnv --> DownloadModels
    DownloadModels --> PlaceModels["Organize Model Files"]
    PlaceModels --> VerifyInstall["Verify Installation with animate.sh"]
    VerifyInstall --> ReadyToUse["Ready to Use MagicAnimate"]
```

Sources: [README.md:82-104]()

## Installation Methods

MagicAnimate provides two installation methods:

### Method 1: Using Conda (Recommended)

Clone the repository and create a conda environment:

```bash
git clone https://github.com/magic-research/magic-animate.git
cd magic-animate
conda env create -f environment.yaml
conda activate manimate
```

### Method 2: Using pip

Clone the repository and install dependencies with pip:

```bash
git clone https://github.com/magic-research/magic-animate.git
cd magic-animate
pip3 install -r requirements.txt
```

Sources: [README.md:86-94]()

## Model Setup

### Required Pretrained Models

MagicAnimate requires several pretrained models:

1. **Base Models**:
   - StableDiffusion v1.5
   - MSE-finetuned VAE

2. **MagicAnimate-specific Models**:
   - Appearance encoder
   - DensePose controlnet
   - Temporal attention module

Sources: [README.md:47-49]()

### Downloading Models

Download models from Hugging Face using git lfs:

```bash
# Install git-lfs if not already installed
git lfs install

# Download models
git clone https://huggingface.co/runwayml/stable-diffusion-v1-5
git clone https://huggingface.co/stabilityai/sd-vae-ft-mse
git clone https://huggingface.co/zcxu-eric/MagicAnimate
```

Sources: [README.md:51-51]()

### Model Directory Structure

The following diagram shows the required directory structure for all pretrained models:

```mermaid
flowchart TD
    Root["magic-animate"] --> PretrainedDir["pretrained_models/"]
    
    PretrainedDir --> MADir["MagicAnimate/"]
    PretrainedDir --> VAEDir["sd-vae-ft-mse/"]
    PretrainedDir --> SDDir["stable-diffusion-v1-5/"]
    
    MADir --> AEDir["appearance_encoder/"]
    MADir --> DPDir["densepose_controlnet/"]
    MADir --> TADir["temporal_attention/"]
    
    AEDir --> AEModel["diffusion_pytorch_model.safetensors"]
    AEDir --> AEConfig["config.json"]
    
    DPDir --> DPModel["diffusion_pytorch_model.safetensors"]
    DPDir --> DPConfig["config.json"]
    
    TADir --> TAModel["temporal_attention.ckpt"]
    
    VAEDir --> VAEConfig["config.json"]
    VAEDir --> VAEModel["diffusion_pytorch_model.safetensors"]
    
    SDDir --> SchedulerDir["scheduler/"]
    SDDir --> TextEncoderDir["text_encoder/"]
    SDDir --> TokenizerDir["tokenizer/"]
    SDDir --> UnetDir["unet/"]
    SDDir --> SDCheckpoint["v1-5-pruned-emaonly.safetensors"]
    
    SchedulerDir --> SCConfig["scheduler_config.json"]
    TextEncoderDir --> TEConfig["config.json"]
    TextEncoderDir --> TEModel["pytorch_model.bin"]
    UnetDir --> UnetModel["diffusion_pytorch_model.bin"]
    UnetDir --> UnetConfig["config.json"]
```

Sources: [README.md:53-81]()

## System Components and Dependencies

The diagram below shows how the installed components relate to MagicAnimate's functional modules:

```mermaid
flowchart TD
    Source["Source Image"] --> AEncoder["Appearance Encoder
    (pretrained_models/MagicAnimate/appearance_encoder)"]
    
    Motion["DensePose Motion"] --> DPControl["DensePose ControlNet
    (pretrained_models/MagicAnimate/densepose_controlnet)"]
    
    AEncoder --> DiffusionModel["Diffusion Model
    (pretrained_models/stable-diffusion-v1-5)"]
    
    DPControl --> DiffusionModel
    
    TempModule["Temporal Attention Module
    (pretrained_models/MagicAnimate/temporal_attention)"] --> DiffusionModel
    
    DiffusionModel --> VAEDecoder["VAE Decoder
    (pretrained_models/sd-vae-ft-mse)"]
    
    VAEDecoder --> Output["Animation Output"]
```

Sources: [README.md:53-81]()

## Key Dependencies

MagicAnimate's core dependencies include:

| Category | Key Dependencies |
|----------|------------------|
| ML Framework | PyTorch (2.0.1), torchvision (0.15.2) |
| Diffusion | diffusers (0.21.4), transformers |
| Acceleration | xformers (0.0.22), CUDA (≥11.3) |
| Media Processing | ffmpeg, opencv-python, imageio, decord |
| User Interface | gradio (for web demo) |

Sources: [environment.yaml:1-189](), [README.md:84-84]()

## Verification

To verify your installation:

1. Ensure all models are correctly placed in the directory structure
2. Run the provided test script:

```bash
bash scripts/animate.sh
```

For single-GPU systems, you can also verify by running the Gradio demo:

```bash
python3 -m demo.gradio_animate
```

Sources: [README.md:96-119]()

## Troubleshooting

Common issues during installation:

- **Missing models**: Ensure all models are downloaded and placed in the correct directories
- **CUDA errors**: Verify your CUDA version is compatible (≥11.3)
- **Memory errors**: MagicAnimate requires significant GPU memory; try reducing batch sizes
- **ffmpeg issues**: Ensure ffmpeg is installed and accessible in your PATH

Sources: [README.md:84-94]()

## Next Steps

After successful installation, see [Usage](#3) for information on running the system, [Model Setup](#2.2) for details about the models, and [Input Data](#4) for preparing source images and motion sequences.

---

# Page: Prerequisites

# Prerequisites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [environment.yaml](environment.yaml)

</details>



This page outlines the minimum hardware and software requirements needed to successfully run MagicAnimate. For information about installing models after preparing your environment, see [Model Setup](#2.2).

## Hardware Requirements

MagicAnimate is a GPU-accelerated system that requires sufficient hardware resources to perform diffusion-based human image animation.

```mermaid
flowchart TD
    subgraph "Hardware Requirements"
        GPU["GPU with CUDA Support
        • NVIDIA GPU with CUDA capability
        • At least 8GB VRAM (16GB+ recommended)
        • Multiple GPUs supported for faster processing"]
        
        CPU["CPU
        • Modern multi-core processor
        • 16GB+ RAM recommended"]
        
        STORAGE["Storage
        • At least 15GB free space
        • SSD recommended for faster model loading"]
    end
```

Sources: [README.md:84]()

## Software Prerequisites

Below are the essential software components required before installing MagicAnimate:

```mermaid
flowchart TD
    subgraph "Software Prerequisites"
        PYTHON["Python Runtime
        • Version ≥ 3.8"]
        
        CUDA["CUDA Toolkit
        • Version ≥ 11.3"]
        
        FFMPEG["FFmpeg
        • Required for video processing"]
        
        CONDA["Conda (Optional)
        • For environment management"]
    end
    
    PYTHON --> INSTALL["MagicAnimate Installation"]
    CUDA --> INSTALL
    FFMPEG --> INSTALL
    CONDA --> INSTALL
```

Sources: [README.md:84-85]()

### Python and CUDA

MagicAnimate requires:
- Python version 3.8 or higher
- CUDA version 11.3 or higher

These are the fundamental requirements as the system relies on PyTorch with CUDA acceleration for diffusion model operations.

Sources: [README.md:84](), [environment.yaml:43-44]()

### FFmpeg

FFmpeg is required for video processing operations, including:
- Reading driving videos
- Writing output animations
- Processing image sequences

You must have FFmpeg installed on your system and accessible in your PATH.

Sources: [README.md:84](), [environment.yaml:184]()

## Python Dependencies

MagicAnimate relies on numerous Python libraries. The key dependencies include:

| Category | Libraries | Purpose |
|----------|-----------|---------|
| **Deep Learning Framework** | torch (2.0.1), torchvision (0.15.2) | Core ML operations |
| **Diffusion Models** | diffusers (0.21.4), transformers, xformers (0.0.22) | Diffusion model processing |
| **Image Processing** | opencv-python, PIL, imageio | Image manipulation |
| **Video Processing** | decord, imageio-ffmpeg, av, ffmpeg-python | Video handling |
| **Utilities** | numpy, scipy, tqdm | Mathematical operations and progress tracking |
| **Web Interface** | gradio | Interactive demo interface |

```mermaid
flowchart TD
    subgraph "Core Dependencies"
        TORCH["torch 2.0.1
        torchvision 0.15.2"]
        
        DIFF["diffusers 0.21.4
        transformers
        xformers 0.0.22"]
        
        IMG["opencv-python
        pillow
        imageio"]
        
        VIDEO["decord
        imageio-ffmpeg
        av
        ffmpeg-python"]
    end
    
    subgraph "Supporting Libraries"
        MATH["numpy
        scipy"]
        
        UTIL["tqdm
        omegaconf"]
        
        WEB["gradio"]
    end
    
    TORCH --> MAGIC["MagicAnimate System"]
    DIFF --> MAGIC
    IMG --> MAGIC
    VIDEO --> MAGIC
    MATH --> MAGIC
    UTIL --> MAGIC
    WEB --> MAGIC
```

Sources: [environment.yaml:62-189]()

### Installing Dependencies

You can install all required dependencies using either conda or pip:

With conda:
```bash
conda env create -f environment.yaml
conda activate manimate
```

With pip:
```bash
pip3 install -r requirements.txt
```

Sources: [README.md:87-94]()

## Directory Structure

For MagicAnimate to function properly, it expects a specific directory structure for model files and checkpoints:

```mermaid
flowchart TD
    ROOT["magic-animate/"]
    PRETRAINED["pretrained_models/"]
    
    MA["MagicAnimate/"]
    AE["appearance_encoder/"]
    CN["densepose_controlnet/"]
    TA["temporal_attention/"]
    
    VAE["sd-vae-ft-mse/"]
    SD["stable-diffusion-v1-5/"]
    
    ROOT --> PRETRAINED
    PRETRAINED --> MA
    PRETRAINED --> VAE
    PRETRAINED --> SD
    
    MA --> AE
    MA --> CN
    MA --> TA
    
    AE --> AE_FILES["• diffusion_pytorch_model.safetensors
    • config.json"]
    
    CN --> CN_FILES["• diffusion_pytorch_model.safetensors
    • config.json"]
    
    TA --> TA_FILES["• temporal_attention.ckpt"]
    
    VAE --> VAE_FILES["• config.json
    • diffusion_pytorch_model.safetensors"]
    
    SD --> SD_COMPONENTS["• scheduler/
    • text_encoder/
    • tokenizer/
    • unet/
    • v1-5-pruned-emaonly.safetensors"]
```

Sources: [README.md:54-80]()

## System Compatibility

MagicAnimate has been designed to work with the following system configurations:

| Component | Single-GPU Mode | Multi-GPU Mode |
|-----------|-----------------|----------------|
| Script | `scripts/animate.sh` | `scripts/animate_dist.sh` |
| Gradio Demo | `demo/gradio_animate.py` | `demo/gradio_animate_dist.py` |
| Requirements | One CUDA-capable GPU | Multiple CUDA-capable GPUs |
| Benefits | Simpler setup | Faster processing |

```mermaid
flowchart LR
    subgraph "System Execution Modes"
        SG["Single-GPU System"]
        MG["Multi-GPU System"]
    end
    
    SG --> SG_SCRIPT["scripts/animate.sh"]
    SG --> SG_DEMO["demo/gradio_animate.py"]
    
    MG --> MG_SCRIPT["scripts/animate_dist.sh"]
    MG --> MG_DEMO["demo/gradio_animate_dist.py"]
```

Sources: [README.md:97-120]()

## Next Steps

After ensuring all prerequisites are met, proceed to [Model Setup](#2.2) to obtain and configure the required model files before running MagicAnimate.

---

# Page: Model Setup

# Model Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



This page explains how to obtain and properly configure all the required model files for MagicAnimate. Proper model setup is essential before attempting to run any animations. For information about running the animation process after model setup, see [Usage](#3).

## Required Models Overview

MagicAnimate requires several pretrained models and special checkpoints to function properly. These include base diffusion models and custom components specific to the animation task.

```mermaid
flowchart TB
    subgraph "Required Models"
        direction TB
        subgraph "Base Models"
            SD["Stable Diffusion v1.5"]
            VAE["MSE-finetuned VAE"]
        end
        
        subgraph "MagicAnimate Components"
            AE["Appearance Encoder"]
            DP["DensePose ControlNet"]
            TA["Temporal Attention"]
        end
    end
    
    subgraph "Animation Pipeline"
        AP["AnimationPipeline"]
    end
    
    SD --> AP
    VAE --> AP
    AE --> AP
    DP --> AP
    TA --> AP
```

Sources: [README.md:46-81]()

## Model Download Instructions

### Step 1: Base Models

Download these required base models from Hugging Face:

1. **Stable Diffusion v1.5**: [https://huggingface.co/runwayml/stable-diffusion-v1-5](https://huggingface.co/runwayml/stable-diffusion-v1-5)
2. **MSE-finetuned VAE**: [https://huggingface.co/stabilityai/sd-vae-ft-mse](https://huggingface.co/stabilityai/sd-vae-ft-mse)

### Step 2: MagicAnimate Checkpoints

Download the custom MagicAnimate checkpoints from:
- [https://huggingface.co/zcxu-eric/MagicAnimate](https://huggingface.co/zcxu-eric/MagicAnimate)

> **Note**: Using `git lfs` is recommended for downloading these large model files from Hugging Face.

Sources: [README.md:46-52]()

## Model Directory Structure

Place the downloaded models in the following directory structure:

```
magic-animate/
└── pretrained_models/
    ├── MagicAnimate/
    │   ├── appearance_encoder/
    │   │   ├── diffusion_pytorch_model.safetensors
    │   │   └── config.json
    │   ├── densepose_controlnet/
    │   │   ├── diffusion_pytorch_model.safetensors
    │   │   └── config.json
    │   └── temporal_attention/
    │       └── temporal_attention.ckpt
    ├── sd-vae-ft-mse/
    │   ├── config.json
    │   └── diffusion_pytorch_model.safetensors
    └── stable-diffusion-v1-5/
        ├── scheduler/
        │   └── scheduler_config.json
        ├── text_encoder/
        │   ├── config.json
        │   └── pytorch_model.bin
        ├── tokenizer/ (all files)
        ├── unet/
        │   ├── diffusion_pytorch_model.bin
        │   └── config.json
        └── v1-5-pruned-emaonly.safetensors
```

Sources: [README.md:54-81]()

## Model Components and Their Roles

The following diagram explains how each model component contributes to the animation pipeline:

```mermaid
graph TD
    subgraph "Model Components"
        SD["stable-diffusion-v1-5<br>Base diffusion model"]
        VAE["sd-vae-ft-mse<br>Latent encoding/decoding"]
        AE["appearance_encoder<br>Source image encoding"]
        CN["densepose_controlnet<br>Motion guidance"]
        TA["temporal_attention<br>Frame consistency"]
    end
    
    subgraph "Animation Process"
        SI["Source Image"] --> AEP["Appearance Encoding"]
        MV["Motion Video"] --> DPP["DensePose Processing"]
        
        AEP --> DF["Diffusion Process"]
        DPP --> DF
        FCS["Frame Consistency"] --> DF
        
        DF --> LatentRep["Latent Representation"]
        LatentRep --> Decode["Decoding"]
        Decode --> Final["Final Animation"]
    end
    
    SD --> DF
    AE --> AEP
    CN --> DPP
    TA --> FCS
    VAE --> Decode
```

Sources: [README.md:46-81]()

### Component Details

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Stable Diffusion v1.5 | `pretrained_models/stable-diffusion-v1-5/` | Base diffusion model that provides the generative capabilities |
| MSE-finetuned VAE | `pretrained_models/sd-vae-ft-mse/` | Variational autoencoder optimized for mean squared error, used for encoding/decoding images to/from latent space |
| Appearance Encoder | `pretrained_models/MagicAnimate/appearance_encoder/` | Processes the source image to extract appearance features |
| DensePose ControlNet | `pretrained_models/MagicAnimate/densepose_controlnet/` | Guides the generation based on human pose information from the driving video |
| Temporal Attention | `pretrained_models/MagicAnimate/temporal_attention/` | Ensures consistency between animation frames |

Sources: [README.md:46-81]()

## Verification

After placing all model files in the correct directory structure, you can verify your setup by running one of the example scripts:

- For single GPU: `bash scripts/animate.sh`
- For multiple GPUs: `bash scripts/animate_dist.sh`

If the script runs without errors related to missing model files, your model setup is correct.

Sources: [README.md:97-104]()

## Troubleshooting Common Model Setup Issues

### Missing Files Errors

If you encounter errors about missing model files, double-check:

1. All required files are downloaded completely
2. Files are placed in the exact directory structure shown above
3. File names match exactly as specified

### Git LFS Issues

If model files appear to be much smaller than expected (a few KB instead of hundreds of MB or GB), this typically indicates a Git LFS issue:

1. Ensure Git LFS is installed: `git lfs install`
2. Clone the repositories again using: `git lfs clone [repository URL]`

### Model Loading Errors

If you encounter errors during model loading:

1. Verify you're using the correct versions of PyTorch and CUDA
2. Ensure you have sufficient GPU memory for the models
3. Check that model files aren't corrupted (try re-downloading)

Sources: [README.md:46-52](), [README.md:83-94]()

---

# Page: Usage

# Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/gradio_animate.py](demo/gradio_animate.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This page explains how to use MagicAnimate to create temporally consistent human image animations. MagicAnimate provides two main interfaces for generating animations: a web-based Gradio interface and a command-line interface (CLI). Both interfaces support single-GPU and multi-GPU execution modes to accommodate different hardware configurations.

For installation instructions, see [Installation](#2).

## Usage Overview

```mermaid
flowchart TD
    subgraph "Usage Options"
        WebInterface["Web Interface (Gradio)"]
        CommandLine["Command Line Interface"]
    end
    
    subgraph "Hardware Configurations"
        SingleGPU["Single GPU Mode"]
        MultiGPU["Multi-GPU Mode"]
    end
    
    subgraph "Inputs"
        SourceImage["Source Image"]
        MotionSequence["Motion Sequence (DensePose)"]
        Parameters["Animation Parameters"]
    end
    
    subgraph "Output"
        Animation["Generated Animation"]
    end
    
    WebInterface --> SingleGPU & MultiGPU
    CommandLine --> SingleGPU & MultiGPU
    
    SourceImage --> Animation
    MotionSequence --> Animation
    Parameters --> Animation
    
    SingleGPU --> Animation
    MultiGPU --> Animation
```

Sources: [README.md:95-119](), [demo/gradio_animate.py:11-38](), [demo/gradio_animate_dist.py:11-38]()

## Common Parameters

Both interfaces use the same set of core parameters to control the animation process:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| Reference Image | Source image to be animated | N/A |
| Motion Sequence | DensePose video that provides the motion | N/A |
| Random Seed | Controls randomness for reproducibility | 1 |
| Sampling Steps | Number of diffusion steps | 25 |
| Guidance Scale | Controls adherence to the motion | 7.5 |

Sources: [demo/gradio_animate.py:45-52](), [demo/gradio_animate_dist.py:60-67]()

## Web Interface

The web interface provides an intuitive way to interact with MagicAnimate through a browser. It's built using Gradio and offers immediate visual feedback.

```mermaid
flowchart LR
    subgraph "Gradio Web Interface"
        UploadImage["Upload Reference Image"]
        UploadVideo["Upload Motion Sequence"]
        SetParams["Set Parameters"]
        ClickAnimate["Click Animate Button"]
        ViewResult["View Animation Result"]
    end
    
    UploadImage --> SetParams
    UploadVideo --> SetParams
    SetParams --> ClickAnimate
    ClickAnimate --> ViewResult
```

Sources: [demo/gradio_animate.py:24-79](), [demo/gradio_animate_dist.py:39-101]()

### Single-GPU Mode

For systems with a single GPU, you can launch the Gradio interface with:

```bash
python3 -m demo.gradio_animate
```

This will start a web server that you can access through your browser.

Sources: [README.md:112-114]()

### Multi-GPU Mode

For systems with multiple GPUs, use the distributed version:

```bash
python3 -m demo.gradio_animate_dist
```

The multi-GPU mode distributes the workload across available GPUs, significantly improving processing speed for complex animations.

Sources: [README.md:116-118]()

## Command Line Interface

The command line interface is ideal for batch processing or integration into automated workflows.

```mermaid
flowchart TD
    subgraph "Command Line Flow"
        PrepareInputs["Prepare Input Files"]
        RunScript["Run Animation Script"]
        CheckOutput["Check Output Directory"]
    end
    
    PrepareInputs --> RunScript
    RunScript --> CheckOutput
    
    subgraph "Scripts"
        SingleGPUScript["animate.sh"]
        MultiGPUScript["animate_dist.sh"]
    end
    
    RunScript --> SingleGPUScript
    RunScript --> MultiGPUScript
```

Sources: [README.md:96-104]()

### Single-GPU Mode

To run MagicAnimate on a single GPU from the command line:

```bash
bash scripts/animate.sh
```

This script processes the animation using a single GPU.

Sources: [README.md:97-100]()

### Multi-GPU Mode

For distributed processing across multiple GPUs:

```bash
bash scripts/animate_dist.sh
```

This distributes the workload, making it faster to generate animations with high-quality settings.

Sources: [README.md:101-104]()

## Parameter Flow

The following diagram illustrates how the input parameters affect the animation generation process:

```mermaid
flowchart TD
    subgraph "User Input Parameters"
        SourceImage["Reference Image"]
        MotionVideo["Motion Sequence"]
        Seed["Random Seed"]
        Steps["Sampling Steps"]
        GuidanceScale["Guidance Scale"]
    end
    
    subgraph "Animation Pipeline"
        AppearanceEncoder["Appearance Encoder"]
        DensePoseControl["DensePose ControlNet"]
        DiffusionModel["Diffusion Model"]
        TemporalAttention["Temporal Attention Module"]
    end
    
    SourceImage --> AppearanceEncoder
    MotionVideo --> DensePoseControl
    Seed --> DiffusionModel
    Steps --> DiffusionModel
    GuidanceScale --> DiffusionModel
    
    AppearanceEncoder --> DiffusionModel
    DensePoseControl --> DiffusionModel
    TemporalAttention --> DiffusionModel
    
    DiffusionModel --> AnimationResult["Animation Result"]
```

Sources: [demo/gradio_animate.py:21-22](), [demo/gradio_animate_dist.py:23-37]()

## Examples

MagicAnimate comes with several built-in examples that demonstrate its capabilities:

1. Mona Lisa animation with running motion
2. Portrait animation with custom motion
3. DALL-E generated image animations
4. Multi-person animation

To use these examples in the Gradio interface, simply click on one of the example cards displayed at the bottom of the page.

Sources: [demo/gradio_animate.py:82-93](), [demo/gradio_animate_dist.py:103-115]()

## Tips for Best Results

- For reference images, use clear, front-facing portraits with good lighting
- Ensure the motion sequence video has clean DensePose tracking
- Experiment with different guidance scale values:
  - Lower values (4-6): More creative but potentially less accurate animations
  - Higher values (7-9): Closer adherence to the motion sequence
- For complex animations, consider using the multi-GPU mode for faster processing
- If results are inconsistent, try a different random seed value

Sources: [demo/gradio_animate.py:45-52](), [demo/gradio_animate_dist.py:60-67]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/gradio_animate.py](demo/gradio_animate.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This document provides technical details about the web interface for MagicAnimate, which enables users to interact with the MagicAnimate animation system through a browser-based GUI. The web interface is built using Gradio and offers both single-GPU and multi-GPU implementations, allowing users to create human image animations without directly using command-line tools. For information about using the command-line interface, see [Command Line Interface](#3.2).

## Overview

MagicAnimate provides two web interface implementations:

1. **Single-GPU Interface**: A direct implementation that processes animations on a single GPU
2. **Multi-GPU Interface**: A distributed implementation that allows processing across multiple GPUs for better performance

Both interfaces provide the same core functionality, allowing users to:
- Upload or select a reference image
- Upload or select a motion sequence video
- Configure animation parameters
- Generate and view the resulting animation

```mermaid
graph TD
    subgraph "MagicAnimate Web Interfaces"
        GSingle["gradio_animate.py<br>(Single GPU)"]
        GMulti["gradio_animate_dist.py<br>(Multi GPU)"]
    end
    
    subgraph "Backend Implementation"
        ASingle["animate.py<br>MagicAnimate class"]
        ADist["animate_dist.py<br>Command-line subprocess"]
    end
    
    subgraph "User Inputs"
        RefImg["Reference Image"]
        MotSeq["Motion Sequence"]
        Params["Generation Parameters<br>- seed<br>- steps<br>- guidance_scale"]
    end
    
    subgraph "Output"
        Animation["Animation Result<br>(MP4 Video)"]
    end
    
    RefImg --> GSingle
    MotSeq --> GSingle
    Params --> GSingle
    
    RefImg --> GMulti
    MotSeq --> GMulti
    Params --> GMulti
    
    GSingle --> ASingle
    GMulti --> ADist
    
    ASingle --> Animation
    ADist --> Animation
```

Sources: [demo/gradio_animate.py](), [demo/gradio_animate_dist.py]()

## Interface Components

Both web interfaces share a common UI layout and components:

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        Header["Header Section<br>Project title and links"]
        
        subgraph "Main Interface"
            AnimResult["Animation Results<br>Video player"]
            
            subgraph "Input Section"
                RefImage["Reference Image<br>Image upload/display"]
                MotionSeq["Motion Sequence<br>Video upload/display"]
                
                subgraph "Parameters"
                    Seed["Random seed<br>Text input"]
                    Steps["Sampling steps<br>Text input"]
                    Guidance["Guidance scale<br>Text input"]
                    Button["Animate Button"]
                end
            end
            
            Examples["Examples Section<br>Predefined animation examples"]
        end
    end
    
    Button --> |"Triggers animation process"| AnimProcess["Animation Generation"]
    RefImage --> AnimProcess
    MotionSeq --> AnimProcess
    Seed --> AnimProcess
    Steps --> AnimProcess
    Guidance --> AnimProcess
    
    AnimProcess --> AnimResult
```

Sources: [demo/gradio_animate.py:24-93](), [demo/gradio_animate_dist.py:39-115]()

### User Interface Elements

The web interface consists of the following elements:

| Component | Type | Description | Default Value |
|-----------|------|-------------|--------------|
| Animation Results | Video | Displays generated animation output | - |
| Reference Image | Image | Upload or select the source image to animate | - |
| Motion Sequence | Video | Upload or select the driving video with motion data | - |
| Random seed | Text input | Seed for random number generation | 1 |
| Sampling steps | Text input | Number of diffusion sampling steps | 25 |
| Guidance scale | Text input | Controls adherence to conditioning | 7.5 |
| Animate Button | Button | Triggers the animation generation process | - |
| Examples | Gallery | Pre-defined examples of source images and motion sequences | - |

Sources: [demo/gradio_animate.py:42-93](), [demo/gradio_animate_dist.py:57-115]()

## Single-GPU Implementation

The single-GPU implementation provides a direct interface to the MagicAnimate animation system using a single GPU.

### Architecture

```mermaid
flowchart LR
    subgraph "Gradio Interface"
        direction TB
        GI["gradio_animate.py"]
        UI["User Interface<br>Components"]
        GI --> UI
    end
    
    subgraph "Animation Backend"
        MA["MagicAnimate class<br>from demo.animate"]
        Animate["animate() function"]
    end
    
    UI -- "User inputs" --> Animate
    Animate -- "Processes animation" --> MA
    MA -- "Returns video" --> UI
```

Sources: [demo/gradio_animate.py:17-22]()

### Implementation Details

The single-GPU implementation:
1. Imports the `MagicAnimate` class from `demo.animate`
2. Creates an instance of the class at startup
3. Defines an `animate()` function that calls the animator with user-provided parameters
4. Sets up Gradio UI components
5. Connects UI events to appropriate handling functions

Key functions:
- `read_video()`: Processes uploaded video files
- `read_image()`: Processes and resizes uploaded images
- `animate()`: Handles the main animation generation process

Sources: [demo/gradio_animate.py:21-79]()

## Multi-GPU Implementation

The multi-GPU implementation enables distributed processing across multiple GPUs for improved performance.

### Architecture

```mermaid
flowchart LR
    subgraph "Gradio Interface"
        direction TB
        GI["gradio_animate_dist.py"]
        UI["User Interface<br>Components"]
        GI --> UI
    end
    
    subgraph "Temporary Storage"
        TmpImg["./demo/tmp/input_reference_image.png"]
        TmpVid["./demo/tmp/input_motion_sequence.mp4"]
        OutDir["demo/outputs/{timestamp}.mp4"]
    end
    
    subgraph "Subprocess Execution"
        CMD["Command Line Process<br>demo.animate_dist"]
    end
    
    UI -- "Save inputs" --> TmpImg
    UI -- "Save inputs" --> TmpVid
    UI -- "Execute subprocess" --> CMD
    CMD -- "Uses multiple GPUs" --> Process["Distributed Animation<br>Processing"]
    Process -- "Saves result" --> OutDir
    OutDir -- "Load result" --> UI
```

Sources: [demo/gradio_animate_dist.py:23-37]()

### Implementation Details

The multi-GPU implementation:
1. Creates temporary directories for input/output files
2. Defines an `animate()` function that:
   - Saves the reference image to a temporary file
   - Creates a unique output path based on timestamp
   - Executes the animation process via command-line subprocess
   - Returns the path to the generated animation
3. Sets up the same Gradio UI components as the single-GPU version
4. Uses helper functions to process inputs

Key differences from single-GPU version:
- Uses file system for data exchange rather than direct calls
- Executes `demo.animate_dist` as a separate process
- Creates timestamp-based output filenames for persistent storage

Sources: [demo/gradio_animate_dist.py:23-101]()

## Example Gallery

Both web interfaces include an examples section that provides pre-defined combinations of reference images and motion sequences. These examples demonstrate the capabilities of MagicAnimate and allow users to quickly test the system.

Pre-defined examples include:
- Mona Lisa with running motion
- Various portrait images with different motion sequences (dancing, running)
- Multi-person source images with corresponding motion sequences

```mermaid
graph TD
    subgraph "Examples Section"
        EX["gr.Examples<br>Component"]
        
        subgraph "Pre-defined Examples"
            E1["monalisa.png + running.mp4"]
            E2["demo4.png + demo4.mp4"]
            E3["dalle2.jpeg + running2.mp4"]
            E4["dalle8.jpeg + dancing2.mp4"]
            E5["multi1_source.png + multi_dancing.mp4"]
        end
    end
    
    EX --> E1
    EX --> E2
    EX --> E3
    EX --> E4
    EX --> E5
    
    E1 --> |"Loads into"| UI["User Interface<br>Input Fields"]
    E2 --> |"Loads into"| UI
    E3 --> |"Loads into"| UI
    E4 --> |"Loads into"| UI
    E5 --> |"Loads into"| UI
```

Sources: [demo/gradio_animate.py:82-93](), [demo/gradio_animate_dist.py:103-115]()

## Launch and Sharing

Both web interfaces are configured to:
1. Launch with sharing enabled (`share=True`)
2. Make the interface publicly accessible through a Gradio-provided URL
3. Automatically open in the default web browser on launch

The multi-GPU version also includes a commented-out queue configuration that can be enabled to manage multiple requests.

Sources: [demo/gradio_animate.py:96](), [demo/gradio_animate_dist.py:117-118]()

## Usage Workflow

The typical workflow for using the web interface is:

1. **Upload or Select Inputs**:
   - Upload a reference image or select from examples
   - Upload a motion sequence video or select from examples

2. **Configure Parameters**:
   - Set random seed for reproducibility
   - Adjust sampling steps (higher = better quality but slower)
   - Set guidance scale (higher = stronger adherence to reference image)

3. **Generate Animation**:
   - Click the "Animate" button
   - Wait for processing to complete

4. **View and Save Results**:
   - Review the generated animation in the video player
   - Download the animation if desired

For high-performance requirements with large inputs or batch processing, users may prefer the [Command Line Interface](#3.2) instead.

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/animate.py](demo/animate.py)
- [demo/animate_dist.py](demo/animate_dist.py)

</details>



This document provides comprehensive information about MagicAnimate's command line interface (CLI), which allows for batch processing and scripting of human image animations. The CLI offers both single-GPU and multi-GPU operation modes for flexibility in different computing environments.

For information about the web-based interactive interface, see [Web Interface](#3.1).

## 1. CLI Overview

MagicAnimate provides two command-line scripts for generating animations:

1. `animate.sh` - For single GPU inference
2. `animate_dist.sh` - For distributed, multi-GPU inference

Both scripts leverage the same underlying animation pipeline while offering different execution environments.

```mermaid
graph TD
    subgraph "Command Line Interface"
        AS["animate.sh<br>(Single GPU)"]
        ADS["animate_dist.sh<br>(Multi GPU)"]
    end
    
    subgraph "Python Implementation"
        AP["animate.py<br>MagicAnimate class"]
        ADP["animate_dist.py<br>Distributed processing"]
    end
    
    subgraph "Animation Pipeline"
        Pipeline["AnimationPipeline"]
    end
    
    AS --> AP
    ADS --> ADP
    AP --> Pipeline
    ADP --> Pipeline
```

Sources: [README.md:97-104]()

## 2. Single GPU Operation

### 2.1 Usage

To run inference on a single GPU, use the `animate.sh` script:

```bash
bash scripts/animate.sh
```

This script calls the `demo/animate.py` file which implements the `MagicAnimate` class for processing a source image with motion sequences.

### 2.2 Parameters

The single GPU CLI accepts several parameters that control the animation generation process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `source_image` | Reference image providing appearance information | - |
| `motion_sequence` | DensePose video that drives the animation | - |
| `random_seed` | Seed for reproducible results (-1 for random) | 1 |
| `step` | Number of inference steps | 25 |
| `guidance_scale` | Controls adherence to conditioning (higher = stronger guidance) | 7.5 |
| `size` | Output image size | 512 |

Sources: [demo/animate.py:128-129]()

## 3. Multi-GPU Operation

### 3.1 Usage

For faster processing using multiple GPUs, use the `animate_dist.sh` script:

```bash
bash scripts/animate_dist.sh
```

This script invokes `demo/animate_dist.py`, which enables distributed processing across multiple GPUs.

### 3.2 Additional Parameters

In addition to the parameters available for single GPU operation, the distributed version includes:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--dist` | Enable distributed processing | `True` |
| `--rank` | GPU rank in distributed setup | 0 |
| `--world_size` | Total number of GPUs to use | 1 |
| `--save_path` | Path to save the output animation | Required |

Sources: [demo/animate_dist.py:220-230]()

## 4. Command Line Execution Flow

The following diagram illustrates the execution flow when using the CLI:

```mermaid
sequenceDiagram
    participant User
    participant Script as "Bash Script (animate.sh/animate_dist.sh)"
    participant Python as "Python Implementation"
    participant Pipeline as "Animation Pipeline"
    participant Models as "Pretrained Models"
    participant Output as "Output Directory"

    User->>Script: Execute with parameters
    Script->>Python: Initialize MagicAnimate
    Python->>Models: Load models (SD, VAE, ControlNet, etc.)
    Python->>Pipeline: Configure pipeline
    
    Note over Python,Pipeline: Process Animation
    
    Python->>Pipeline: Process source image
    Python->>Pipeline: Process motion sequence
    Pipeline->>Pipeline: Generate animation frames
    Pipeline->>Output: Save animation video
    Output->>User: Return animation path
```

Sources: [demo/animate.py:45-194](), [demo/animate_dist.py:42-189]()

## 5. Implementation Architecture

The command line tools are structured as follows:

```mermaid
classDiagram
    class "MagicAnimate" {
        +appearance_encoder
        +reference_control_writer
        +reference_control_reader
        +pipeline
        +L
        +__init__(config)
        +__call__(source_image, motion_sequence, random_seed, step, guidance_scale, size)
    }
    
    class "AnimationPipeline" {
        +vae
        +text_encoder
        +tokenizer
        +unet
        +controlnet
        +scheduler
        +__call__(prompt, num_inference_steps, guidance_scale, ...)
    }
    
    class "CLI_Parameters" {
        +config
        +reference_image
        +motion_sequence
        +random_seed
        +step
        +guidance_scale
    }
    
    "MagicAnimate" --> "AnimationPipeline" : uses
    "CLI_Parameters" --> "MagicAnimate" : configures
```

Sources: [demo/animate.py:45-73](), [demo/animate_dist.py:42-72]()

## 6. Configuration Options

The CLI tools utilize configuration files to set up the animation pipeline. The primary configuration files are:

1. `configs/prompts/animation.yaml` - Main configuration file
2. Additional inference configuration file specified in the main config

These files control various aspects of the animation process, including:

- Paths to pretrained models
- Model parameters
- Inference settings
- Motion module configuration

Example configuration path from the code:
```python
config = OmegaConf.load("configs/prompts/animation.yaml")
inference_config = OmegaConf.load(config.inference_config)
```

Sources: [demo/animate.py:46-53](), [demo/animate_dist.py:50-52]()

## 7. Sample CLI Command

Here's an example of running the multi-GPU CLI with explicit parameters:

```bash
python -m demo.animate_dist \
  --reference_image "inputs/applications/source_image/man_in_suit.png" \
  --motion_sequence "inputs/applications/driving/densepose/dance1.mp4" \
  --random_seed 42 \
  --step 30 \
  --guidance_scale 7.5 \
  --save_path "outputs/animations/dance_animation.mp4" \
  --dist True \
  --world_size 2
```

Sources: [demo/animate_dist.py:219-230]()

## 8. Output

The CLI generates animation outputs in MP4 format. For single GPU operations, outputs are saved to `demo/outputs/` with a timestamp-based filename. For distributed operations, the output is saved to the path specified by the `--save_path` parameter.

The output video displays:
1. The source image (repeated for all frames)
2. The motion control sequence frames
3. The generated animation frames

Sources: [demo/animate.py:187-192](), [demo/animate_dist.py:186-187]()

---

# Page: Input Data

# Input Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [inputs/applications/driving/densepose/dancing2.mp4](inputs/applications/driving/densepose/dancing2.mp4)
- [inputs/applications/driving/densepose/demo4.mp4](inputs/applications/driving/densepose/demo4.mp4)
- [inputs/applications/source_image/demo4.png](inputs/applications/source_image/demo4.png)

</details>



This page documents the types of input data required for the MagicAnimate animation system and explains how these inputs are processed through the animation pipeline. For information about using these inputs through the system's interfaces, see [Usage](#3).

MagicAnimate requires two primary input types to generate animations:
1. Source images that define the visual appearance to be preserved
2. Motion sequences (DensePose videos) that define the movements to be applied

## Input Data Flow

```mermaid
flowchart LR
    subgraph "Input Data"
        SI["Source Image\n(inputs/applications/source_image/)"]
        DV["Motion Sequence\n(inputs/applications/driving/densepose/)"]
    end
    
    subgraph "Processing Components"
        AE["Appearance Encoder"]
        DC["DensePose ControlNet"]
        TA["Temporal Attention Module"]
    end
    
    subgraph "Animation Generation"
        UNet["UNet Diffusion Model"]
        VAE["VAE Decoder"]
    end
    
    SI --> AE
    DV --> DC
    
    AE --> UNet
    DC --> UNet
    TA --> UNet
    
    UNet --> VAE
    VAE --> AR["Animation Result"]
```

Sources: High-Level System Architecture diagram, Data Flow Diagram

## Source Images

Source images provide the appearance reference that will be maintained throughout the animation.

### Location and Format
- **Directory**: `inputs/applications/source_image/`
- **File Types**: PNG, JPG
- **Example**: `demo4.png` (included in the repository)
- **Content**: Single person in frame with clear visibility
- **Resolution**: Sufficient for detail extraction (typically 512×512 pixels or higher)

### Technical Processing

Source images are processed by the Appearance Encoder component which extracts visual features:

```mermaid
flowchart TD
    SI["Source Image"] --> AE["Appearance Encoder"]
    AE --> FM["Feature Maps"]
    FM --> FB["Fusion Blocks (mid+up)"]
    
    DC["DensePose Control"] --> FB
    TE["Text Encoder"] --> FB
    
    FB --> DM["Diffusion Process"]
    DM --> LR["Latent Representation"]
    LR --> VAE["VAE Decoder"]
    VAE --> AF["Animation Frame"]
```

Sources: Model Component Architecture diagram, Technical Implementation Overview

The Appearance Encoder captures visual characteristics including:
- Identity features (facial appearance, body type)
- Clothing details (style, color, texture)
- Overall visual style and attributes

These features are injected into the UNet's fusion blocks to guide the generation process while allowing pose modifications based on the motion sequence.

## Motion Sequences (DensePose)

Motion sequences provide the movement patterns that drive the animation using DensePose representation.

### Location and Format
- **Directory**: `inputs/applications/driving/densepose/`
- **Format**: Videos with frame-by-frame DensePose representations
- **Content**: Human motion sequences that define the animation's movement

### DensePose Technology

DensePose is a dense human pose estimation technology that maps RGB image pixels to a 3D surface model of the human body. This creates a detailed body part segmentation map that enables precise pose transfer between subjects.

```mermaid
flowchart TD
    RF["RGB Video Frame"] --> DP["DensePose Estimation"]
    DP --> BM["Body Part Map"]
    BM --> UV["UV Coordinates"]
    UV --> DC["DensePose ControlNet"]
    DC --> CG["Control Guidance"]
    CG --> UNet["UNet Diffusion Model"]
    
    AE["Appearance Features"] --> UNet
    TA["Temporal Attention"] --> UNet
    
    UNet --> LR["Latent Representation"]
    LR --> VAE["VAE Decoder"]
    VAE --> AF["Animation Frame"]
```

Sources: Data Flow Diagram, Model Component Architecture diagram

### Technical Processing

The DensePose motion sequences are processed by the DensePose ControlNet, which:
1. Interprets the pose data frame by frame
2. Extracts structural information about body pose and movement
3. Provides conditioning signals to the UNet Diffusion Model
4. Guides the generation process to follow the reference motion

The ControlNet serves as a specialized conditioning mechanism that ensures the generated animation follows the structural guidance from the motion sequence.

## Integration in Animation Pipeline

The animation pipeline integrates both input types through several key components:

1. **Appearance Encoding**: Source image → Appearance Encoder → Feature maps
2. **Motion Control**: DensePose video → DensePose ControlNet → Structural guidance
3. **Feature Fusion**: Fusion blocks combine appearance and motion information
4. **Temporal Consistency**: Temporal Attention module ensures frame-to-frame consistency
5. **Diffusion Process**: UNet generates frames balancing appearance preservation and motion fidelity
6. **VAE Decoding**: VAE decoder transforms latent representations to final animation frames

This approach enables MagicAnimate to create temporally consistent animations that maintain the visual identity of the source image while accurately following the motion pattern from the driving video.

Sources: Technical Implementation Overview, Data Flow Diagram, Model Component Architecture diagram

## Input Data Examples

The repository contains example data in the following directories:
- Source Images: `inputs/applications/source_image/`
- Motion Sequences: `inputs/applications/driving/densepose/`

These examples can be used to test the animation system and understand the expected input formats.

Sources: High-Level System Architecture diagram

---

# Page: Source Images

# Source Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inputs/applications/source_image/demo4.png](inputs/applications/source_image/demo4.png)

</details>



Source images form a critical input component for the MagicAnimate system, providing the visual appearance that will be animated according to motion sequences. This page describes requirements and best practices for preparing source images for optimal animation results. For information about motion sequences that drive the animation, see [Motion Sequences](#4.2).

## Role in Animation Process

Source images serve as the appearance reference for generating animations. The system's Appearance Encoder extracts visual features from the source image, which are then combined with motion information from DensePose sequences to create temporally consistent animations that maintain the identity and style of the original source image.

```mermaid
flowchart LR
    subgraph "Input Processing"
        direction TB
        SI["Source Image"] --> AE["Appearance Encoder"]
        AE --> AE_Features["Appearance Features"]
    end
    
    subgraph "Animation Generation"
        direction TB
        DV["DensePose Motion"] --> DPC["DensePose ControlNet"]
        AE_Features --> Fusion["Feature Fusion"]
        DPC --> Fusion
        Fusion --> DM["Diffusion Model"]
        DM --> Animation["Animated Output"]
    end
    
    SI --> |"Preserves<br>Appearance"| Animation
    DV --> |"Provides<br>Motion"| Animation
```

**Diagram: Source Image Data Flow in MagicAnimate**

Sources: [README.md:31-40]()

## Image Requirements

Source images must meet certain requirements to work effectively with the MagicAnimate system:

| Requirement | Description |
|-------------|-------------|
| Content | Human subject, preferably with full body visible |
| Background | Clean backgrounds work best; complex backgrounds may affect results |
| Subject Position | Centered in frame with good separation from background |
| Format | Common image formats (PNG, JPG) |
| Resolution | Sufficient resolution for appearance details (recommended 512x512 or higher) |
| Pose | Natural pose that clearly shows subject features |

The source image should contain the human subject whose appearance will be preserved during animation. The system works by transferring the visual characteristics (clothing, physical features, style) while applying motion from the driving video.

```mermaid
graph TD
    subgraph "Source Image Processing"
        direction TB
        SI["Source Image"] --> |"Input"| AEP["Appearance Encoding Process"]
        AEP --> |"using AppearanceEncoder"| AF["Appearance Features"]
        AF --> FB["Fusion with Motion Features"]
    end
    
    subgraph "Appearance Encoder Architecture"
        direction TB
        Input["Image Input"] --> |"Feature Extraction"| Conv["Convolutional Layers"]
        Conv --> Enc["Encoder Blocks"]
        Enc --> Features["Feature Maps"]
    end
    
    SI --> |"Preserves"| I["Identity"]
    SI --> |"Preserves"| C["Clothing"]
    SI --> |"Preserves"| S["Style"]
```

**Diagram: Source Image Processing and Feature Extraction**

Sources: [README.md:46-54]()

## File Organization

Source images should be placed in the designated directory structure to be accessible to the MagicAnimate system:

```
magic-animate/
└── inputs/
    └── applications/
        └── source_image/
            └── [your_source_images.jpg/png]
```

The system will access images from this location when running both command-line and web interface animations.

Sources: [README.md:97-104]()

## Best Practices

For optimal animation results, consider the following recommendations when selecting and preparing source images:

1. **Subject Visibility**: Ensure the subject is clearly visible and not obscured by accessories or complex poses.

2. **Lighting**: Use images with even, good lighting that shows the subject's details clearly.

3. **Framing**: Choose images where the subject occupies a significant portion of the frame but with some space around them.

4. **Expression**: Neutral expressions often work best as they provide a clean starting point for animation.

5. **Clothing Detail**: Complex clothing patterns and details are preserved in the animation, so select images where these elements are visible if they're important to your result.

6. **Image Quality**: Higher quality source images generally produce better animations. Avoid blurry, pixelated, or low-resolution images.

7. **Single Subject**: Images containing a single person work best; multiple subjects may cause unpredictable results.

## Processing Pipeline

The source image undergoes several processing steps in the MagicAnimate system:

```mermaid
flowchart LR
    SI["Source Image"] --> AE["Appearance Encoder<br>Feature Extraction"]
    AE --> FeatureMap["Appearance Feature Maps"]
    
    DP["DensePose<br>Motion Sequence"] --> CN["ControlNet<br>Processing"]
    CN --> MotionCues["Motion Control Signals"]
    
    FeatureMap --> FusionBlock["AppearanceControlledDiffusion<br>Feature Fusion"]
    MotionCues --> FusionBlock
    FusionBlock --> DM["UNet Diffusion<br>Model"]
    DM --> LD["Latent Diffusion"]
    LD --> VAE["VAE Decoder"]
    VAE --> Animation["Animated Output<br>Frame Sequence"]
```

**Diagram: Complete Source Image Processing Pipeline**

Sources: [README.md:46-54](), [README.md:97-104]()

## Source Image Examples

While specific examples aren't provided in the repository, ideal source images typically:

- Show a full person in a neutral pose
- Have good lighting and clear visibility
- Feature the subject against a simple background
- Have sufficient resolution for capturing appearance details

The system works by encoding the visual appearance from the source image, then applying motion from DensePose sequences while preserving the original appearance characteristics throughout the animation.

---

# Page: Motion Sequences

# Motion Sequences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inputs/applications/driving/densepose/dancing2.mp4](inputs/applications/driving/densepose/dancing2.mp4)
- [inputs/applications/driving/densepose/demo4.mp4](inputs/applications/driving/densepose/demo4.mp4)

</details>



This document explains Motion Sequences in MagicAnimate, which are the driving videos that provide the motion information used to animate source images. Motion Sequences are represented as DensePose visualizations that capture human pose and body surface information. For information about source images, see [Source Images](#4.1).

## What are Motion Sequences?

Motion Sequences in MagicAnimate are the driving videos that determine how the subject in the source image will move in the generated animation. These sequences provide temporal motion information through DensePose representations, which map the human body surface to a standardized UV coordinate system.

Unlike regular RGB videos, MagicAnimate uses DensePose visualizations that represent the human body as a colored surface map, where different body parts are coded with specific colors and patterns. This representation makes it easier for the system to understand and transfer pose and motion.

```mermaid
graph LR
    subgraph "Motion Sequence Components"
        DV["Driving Video<br>(Human Movement)"] --> DP["DensePose<br>Representation"]
        DP --> TS["Temporal Sequence<br>of Poses"]
    end
    
    subgraph "Body Surface Mapping"
        TS --> BPM["Body Part<br>Mapping"]
        TS --> SDM["Surface Density<br>Mapping"]
        TS --> UVM["UV Coordinate<br>Mapping"]
    end
```

Sources: README.md

## DensePose Representation

DensePose is a dense regression system that maps all human pixels of an RGB image to the 3D surface of the human body. It provides a more detailed representation than traditional keypoint-based pose estimation.

### Key Characteristics of DensePose:

- Maps each pixel belonging to a human body to a specific body part
- Assigns UV coordinates within each body part
- Creates a continuous surface representation rather than just skeletal joints
- Provides consistent mapping across different poses and viewpoints

```mermaid
graph TD
    subgraph "DensePose Technical Structure"
        RGB["RGB Video Frame"] --> DPD["DensePose<br>Detection"]
        DPD --> BPS["Body Part<br>Segmentation"]
        DPD --> UVC["UV Coordinate<br>Assignment"]
        BPS --> DPV["DensePose<br>Visualization"]
        UVC --> DPV
    end
    
    subgraph "Body Surface Mapping"
        DPV --> BPA["24 Body<br>Parts"]
        DPV --> UVM["UV Surface<br>Coordinates"]
    end
    
    subgraph "Implementation"
        BPA --> CN["DensePose ControlNet<br>Input"]
        UVM --> CN
        CN --> AP["Animation<br>Pipeline"]
    end
```

Sources: README.md

## Directory Structure and Format

Motion Sequences in MagicAnimate are stored as preprocessed DensePose visualization videos. The repository maintains a specific directory structure for organizing these files.

```mermaid
graph TD
    subgraph "Motion Sequence Directory Structure"
        root["inputs/"] --> apps["applications/"]
        apps --> drv["driving/"]
        drv --> dps["densepose/"]
        dps --> mv1["motion_video_1.mp4"]
        dps --> mv2["motion_video_2.mp4"]
        dps --> mv3["motion_video_3.mp4"]
    end
```

Sources: README.md

## DensePose Processing Pipeline

The following diagram illustrates how a raw input video is converted into a DensePose representation that can be used as a Motion Sequence in MagicAnimate:

```mermaid
flowchart LR
    subgraph "DensePose Processing"
        IV["Input Video"] --> HR["Human<br>Detection"]
        HR --> DPE["DensePose<br>Estimation"]
        DPE --> DPR["DensePose<br>Rendering"]
        DPR --> MS["Motion<br>Sequence"]
    end
    
    subgraph "Integration with Animation System"
        MS --> DPC["DensePoseControlNet<br>/pretrained_models/MagicAnimate/densepose_controlnet/"]
        DPC --> UNet["UNet<br>Diffusion Model"]
        SI["Source<br>Image"] --> AE["Appearance<br>Encoder"]
        AE --> UNet
        UNet --> OUT["Animation<br>Output"]
    end
```

Sources: README.md

## Technical Integration

The Motion Sequence integrates with MagicAnimate's DensePose ControlNet, which guides the diffusion model to generate frames that follow the motion specified in the sequence while maintaining the appearance of the source image.

### Data Flow from Motion Sequence to Animation

```mermaid
flowchart LR
    subgraph "Motion Sequence Processing"
        MS["Motion Sequence<br>(DensePose Video)"] --> FR["Frame<br>Extraction"]
        FR --> DPC["DensePose<br>ControlNet"]
    end
    
    subgraph "Animation Pipeline Components"
        DPC --> CB["Control<br>Blocks"]
        CB --> DM["Diffusion<br>Model"]
        TA["Temporal<br>Attention"] --> DM
        AE["Appearance<br>Encoder"] --> DM
        DM --> VAE["VAE<br>Decoder"]
        VAE --> AF["Animation<br>Frames"]
    end
    
    AF --> VC["Video<br>Compilation"]
    VC --> FV["Final<br>Animation"]
```

Sources: README.md

## Requirements and Best Practices

For optimal results when using Motion Sequences in MagicAnimate:

| Requirement | Description |
|-------------|-------------|
| Format | DensePose visualization videos (MP4) |
| Resolution | Consistent with source image for best results |
| Frame Rate | Typically 24-30 FPS |
| Duration | Can vary; longer sequences require more processing time |
| Content | Clear human figure with minimal occlusion |
| Background | DensePose isolates the human figure; background irrelevant |

### Technical Considerations

- Motion Sequences should contain only one primary human subject for best results
- The pose sequence should have good DensePose detection quality
- Extreme poses or unusual camera angles may result in lower quality animations
- Temporal consistency in the Motion Sequence directly impacts the smoothness of the final animation

Sources: README.md

## System Integration

The DensePose ControlNet module processes the Motion Sequence frames to guide the diffusion process. This component is loaded from the pretrained models directory and integrated into the animation pipeline.

```mermaid
flowchart TB
    subgraph "Component Integration"
        MS["Motion Sequence"] --> DPC["DensePoseControlNet<br>/pretrained_models/MagicAnimate/densepose_controlnet/"]
        DPC --> FP["fusion_blocks"]
        SI["Source Image"] --> AE["AppearanceEncoder<br>/pretrained_models/MagicAnimate/appearance_encoder/"]
        AE --> FP
        FP --> DM["Diffusion Process"]
        TA["TemporalAttention<br>/pretrained_models/MagicAnimate/temporal_attention/"] --> DM
        DM --> ANI["Animation Output"]
    end
```

The Motion Sequence serves as a control signal that determines how the person in the source image will move, while maintaining the appearance characteristics (clothing, facial features, etc.) from the source image.

Sources: README.md

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/inference/inference.yaml](configs/inference/inference.yaml)
- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



The MagicAnimate system uses YAML-based configuration files to control the animation generation process. This page documents the configuration system, explaining the available parameters and how they affect the animation output and performance.

For information about using the configured system, see [Usage](#3).

## Configuration System Overview

MagicAnimate utilizes two primary configuration files:

1. **Animation Configuration** (`animation.yaml`): Controls model paths, input/output settings, and high-level animation parameters
2. **Inference Configuration** (`inference.yaml`): Defines technical parameters for the diffusion model and temporal attention mechanisms

```mermaid
graph TD
    subgraph "Configuration System"
        AC["Animation Config<br>(animation.yaml)"] --> AP["Animation Pipeline"]
        AC -->|"references"| IC["Inference Config<br>(inference.yaml)"]
        IC --> AP
    end
    
    subgraph "Key Configuration Areas"
        MP["Model Paths"]
        IP["Input Parameters"]
        AP["Animation Parameters"] 
        DP["Diffusion Parameters"]
        TP["Temporal Parameters"]
        OP["Output Settings"]
    end
    
    AC --> MP
    AC --> IP
    AC --> AP
    AC --> OP
    IC --> DP
    IC --> TP
```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Animation Configuration File

The main configuration file (`animation.yaml`) defines paths to pre-trained models, input data sources, and core animation parameters. This file serves as the primary entry point for configuring the animation process.

### Model Paths

These parameters specify paths to the required pre-trained models:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `pretrained_model_path` | Base Stable Diffusion model | "pretrained_models/stable-diffusion-v1-5" |
| `pretrained_vae_path` | VAE model (autoencoder) | "pretrained_models/sd-vae-ft-mse" |
| `pretrained_controlnet_path` | DensePose ControlNet | "pretrained_models/MagicAnimate/densepose_controlnet" |
| `pretrained_appearance_encoder_path` | Appearance encoder | "pretrained_models/MagicAnimate/appearance_encoder" |
| `pretrained_unet_path` | Custom UNet (if used) | "" (empty = use base model's UNet) |
| `motion_module` | Temporal attention module | "pretrained_models/MagicAnimate/temporal_attention/temporal_attention.ckpt" |

Sources: [configs/prompts/animation.yaml:1-7]()

### Input Data Configuration

These parameters define the source materials for animation:

| Parameter | Description | Type |
|-----------|-------------|------|
| `source_image` | Paths to source images containing the appearance to animate | List of strings |
| `video_path` | Paths to driving videos with DensePose motion sequences | List of strings |

Example:
```yaml
source_image:
  - "inputs/applications/source_image/monalisa.png"
  - "inputs/applications/source_image/demo4.png"
video_path:
  - "inputs/applications/driving/densepose/running.mp4"
  - "inputs/applications/driving/densepose/demo4.mp4"
```

Sources: [configs/prompts/animation.yaml:17-28]()

### Animation Core Parameters

These parameters control the fundamental aspects of the animation generation:

| Parameter | Description | Default/Example |
|-----------|-------------|-----------------|
| `fusion_blocks` | Which fusion blocks to use for appearance and motion integration | "midup" |
| `seed` | Random seed(s) for reproducibility | [1] |
| `steps` | Number of diffusion steps | 25 |
| `guidance_scale` | Controls adherence to guidance signal | 7.5 |
| `size` | Output resolution (pixels) | 512 |

Sources: [configs/prompts/animation.yaml:11-15,31]()

### Frame Processing Parameters

These parameters control how frames are selected and processed:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `L` | Total number of frames to process | 16 |
| `S` | Frame stride (to skip frames) | 1 |
| `I` | Starting frame index | 0 |
| `offset` | Frame offset | 0 |
| `max_length` | Maximum sequence length (null = no limit) | null |
| `clip` | Frame clipping parameter | 0 |

Sources: [configs/prompts/animation.yaml:32-37]()

### Output Configuration

These parameters control output file generation:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `savename` | Custom name for output file | null (automatic naming) |
| `video_type` | Type of video processing | "condition" |
| `invert_video` | Whether to invert the video | false |
| `save_individual_videos` | Save each animation separately | false |

Sources: [configs/prompts/animation.yaml:9,38-40]()

### Inference Configuration Reference

This parameter links to the detailed inference configuration:

```yaml
inference_config: "configs/inference/inference.yaml"
```

Sources: [configs/prompts/animation.yaml:30]()

## Inference Configuration File

The inference configuration file (`inference.yaml`) contains technical parameters controlling the underlying diffusion model and temporal attention mechanisms.

```mermaid
graph LR
    subgraph "inference.yaml"
        UA["unet_additional_kwargs"] --> MM["Motion Module<br>Parameters"]
        UA --> TA["Temporal<br>Attention<br>Parameters"]
        NS["noise_scheduler_kwargs"] --> DP["Diffusion<br>Process<br>Parameters"]
    end
```

Sources: [configs/inference/inference.yaml]()

### UNet and Motion Module Parameters

The UNet parameters control the neural network architecture used for diffusion:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `unet_use_cross_frame_attention` | Enable cross-frame attention | false |
| `unet_use_temporal_attention` | Enable temporal attention | false |
| `use_motion_module` | Use motion module for temporal consistency | true |
| `motion_module_resolutions` | Resolutions at which to apply motion module | [1, 2, 4, 8] |
| `motion_module_mid_block` | Apply motion module to middle block | false |
| `motion_module_decoder_only` | Only apply to decoder | false |
| `motion_module_type` | Type of motion module | "Vanilla" |

Sources: [configs/inference/inference.yaml:1-12]()

### Temporal Attention Parameters

These parameters configure the temporal attention mechanism:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_attention_heads` | Number of attention heads | 8 |
| `num_transformer_block` | Number of transformer blocks | 1 |
| `attention_block_types` | Types of attention blocks | ["Temporal_Self", "Temporal_Self"] |
| `temporal_position_encoding` | Use temporal position encoding | true |
| `temporal_position_encoding_max_len` | Maximum length for position encoding | 24 |
| `temporal_attention_dim_div` | Dimension divisor for attention | 1 |

Sources: [configs/inference/inference.yaml:13-21]()

### Noise Scheduler Parameters

The noise scheduler parameters control the diffusion process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `beta_start` | Starting beta value | 0.00085 |
| `beta_end` | Ending beta value | 0.012 |
| `beta_schedule` | Schedule type for beta values | "linear" |

Sources: [configs/inference/inference.yaml:23-26]()

## Configuration Impact on Animation Pipeline

The following diagram illustrates how configuration parameters influence different components of the animation generation pipeline:

```mermaid
flowchart TD
    subgraph "Configuration Files"
        AC["animation.yaml"]
        IC["inference.yaml"]
    end
    
    subgraph "Model Components"
        SD["StableDiffusionModel"]
        VAE["VAE_Module"]
        CN["DensePoseControlNet"]
        AE["AppearanceEncoder"]
        MM["MotionModule"]
    end
    
    subgraph "Animation Pipeline"
        IP["InputProcessing"]
        DF["DiffusionProcess"]
        TP["TemporalProcessing"]
        OP["OutputGeneration"]
    end
    
    AC -->|"pretrained_model_path"| SD
    AC -->|"pretrained_vae_path"| VAE
    AC -->|"pretrained_controlnet_path"| CN
    AC -->|"pretrained_appearance_encoder_path"| AE
    AC -->|"motion_module"| MM
    
    AC -->|"source_image, video_path"| IP
    AC -->|"steps, guidance_scale"| DF
    AC -->|"L, S, I, offset"| TP
    
    IC -->|"unet_additional_kwargs"| DF
    IC -->|"motion_module_kwargs"| TP
    IC -->|"noise_scheduler_kwargs"| DF
    
    AC -->|"size, savename"| OP
```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Common Configuration Scenarios

### Basic Animation Generation

For standard animation generation, you'll primarily need to modify:

1. Input paths in `animation.yaml`:
   ```yaml
   source_image:
     - "path/to/your/source_image.png"
   video_path:
     - "path/to/your/densepose_video.mp4"
   ```

2. Basic animation parameters:
   ```yaml
   size: 512      # Output resolution
   steps: 25      # More steps = higher quality but slower
   seed: [42]     # Change for different variations
   ```

### Quality vs. Performance Tuning

To balance animation quality and generation speed:

1. **Higher Quality (slower):**
   ```yaml
   steps: 50              # Increase steps
   guidance_scale: 9.0    # Increase guidance scale
   ```

2. **Faster Generation (lower quality):**
   ```yaml
   steps: 15              # Decrease steps
   size: 256              # Decrease resolution
   ```

### Advanced Temporal Control

For more control over the temporal aspects:

1. To process fewer frames or skip frames:
   ```yaml
   L: 8       # Process only 8 frames
   S: 2       # Use every other frame
   I: 10      # Start from frame 10
   ```

2. To adjust temporal consistency via `inference.yaml`:
   ```yaml
   motion_module_kwargs:
     num_attention_heads: 12
     temporal_position_encoding_max_len: 32
   ```

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

## Configuration File Relationship

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line<br>Interface"]
        Web["Web Interface<br>(Gradio)"]
    end
    
    subgraph "Configuration Files"
        AC["animation.yaml"]
        IC["inference.yaml"]
    end
    
    CLI -->|"loads"| AC
    Web -->|"loads/modifies"| AC
    AC -->|"references"| IC
    
    subgraph "AnimationPipeline"
        AP["AnimationPipeline class"]
        DS["Diffusion Scheduler"]
        MC["Motion Control"]
        TE["Temporal Engine"]
    end
    
    AC -->|"configures"| AP
    IC -->|"configures"| DS
    IC -->|"configures"| TE
```

Sources: [configs/prompts/animation.yaml:30](), [configs/inference/inference.yaml]()

## Configuration Best Practices

1. **Model Paths**: Ensure all model paths are correct before running animations

2. **Source Material Quality**:
   - Source images should be clear, well-lit, and ideally with a simple background
   - DensePose videos should have clear, well-defined human motion

3. **Parameter Tuning**:
   - Start with default parameters and adjust incrementally
   - When changing temporal parameters, make small adjustments to maintain stability
   - Save configurations that work well for future reference

4. **Resource Considerations**:
   - Higher resolution (size) and more steps require more GPU memory
   - Processing more frames (larger L) increases memory usage and generation time
   - For longer videos, consider processing in segments

Sources: [configs/prompts/animation.yaml](), [configs/inference/inference.yaml]()

---

# Page: Animation Parameters

# Animation Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



This page documents the configuration parameters that control the animation generation process in MagicAnimate. These parameters determine how the system uses source images, driving videos, and various models to create temporally consistent animations. For information about inference settings that affect performance and quality, see [Inference Settings](#5.2).

## Overview of Animation Parameters

Animation parameters in MagicAnimate are primarily defined in the animation configuration file. These parameters control various aspects of the animation process, from model paths to diffusion settings.

```mermaid
flowchart TD
    subgraph "Animation Parameters"
        direction TB
        ModelPaths["Model Paths"]
        DiffusionParams["Diffusion Parameters"]
        InputParams["Input Parameters"]
        OutputParams["Output Parameters"]
        AdvancedParams["Advanced Parameters"]
    end
    
    ModelPaths --> |"Controls"| Models["Pre-trained Models"]
    DiffusionParams --> |"Adjusts"| DiffProcess["Diffusion Process"]
    InputParams --> |"Defines"| InputData["Source Images & Motion"]
    OutputParams --> |"Configures"| Results["Animation Results"]
    AdvancedParams --> |"Fine-tunes"| Pipeline["Animation Pipeline"]
    
    Models --> Pipeline
    DiffProcess --> Pipeline
    InputData --> Pipeline
    Pipeline --> Results
```

Sources: [configs/prompts/animation.yaml:1-40]()

## Model Path Parameters

These parameters specify the locations of the pre-trained models used in the animation pipeline.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `pretrained_model_path` | Path to the base Stable Diffusion model | `"pretrained_models/stable-diffusion-v1-5"` |
| `pretrained_vae_path` | Path to the VAE model | `"pretrained_models/sd-vae-ft-mse"` |
| `pretrained_controlnet_path` | Path to the DensePose ControlNet model | `"pretrained_models/MagicAnimate/densepose_controlnet"` |
| `pretrained_appearance_encoder_path` | Path to the Appearance Encoder model | `"pretrained_models/MagicAnimate/appearance_encoder"` |
| `pretrained_unet_path` | Optional path to a custom UNet model | `""` (empty = use default) |
| `motion_module` | Path to the temporal attention model | `"pretrained_models/MagicAnimate/temporal_attention/temporal_attention.ckpt"` |

```mermaid
graph LR
    subgraph "MagicAnimate Model Components"
        direction TB
        SD["stable-diffusion-v1-5"]
        VAE["sd-vae-ft-mse"]
        CN["densepose_controlnet"]
        AE["appearance_encoder"]
        TM["temporal_attention.ckpt"]
    end
    
    subgraph "Animation Pipeline"
        direction TB
        SRC["Source Image"] --> AppEnc["Appearance Encoding"]
        DRV["Driving Video"] --> MotCtr["Motion Control"]
        AppEnc --> Diff["Diffusion Process"]
        MotCtr --> Diff
        Diff --> |"With Temporal<br>Consistency"| Out["Animation Output"]
    end
    
    SD --> Diff
    VAE --> Diff
    CN --> MotCtr
    AE --> AppEnc
    TM --> Diff
```

Sources: [configs/prompts/animation.yaml:1-7]()

## Diffusion Process Parameters

These parameters control the diffusion process that generates animation frames.

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `seed` | Random seed for generation (affects results) | `[1]` (array allows multiple seeds) |
| `steps` | Number of diffusion steps (more = higher quality but slower) | `25` |
| `guidance_scale` | Controls adherence to conditions (higher = stronger control) | `7.5` |
| `fusion_blocks` | Controls which blocks are used for fusion of appearance and motion | `"midup"` |

The `fusion_blocks` parameter specifically controls how appearance and motion information are combined in the UNet blocks. The "midup" setting uses both middle blocks and upsampling blocks for fusion.

Sources: [configs/prompts/animation.yaml:11-15]()

## Input Data Parameters

These parameters define the source images and driving videos used for animation.

| Parameter | Description | Example |
|-----------|-------------|---------|
| `source_image` | List of paths to source images | `["inputs/applications/source_image/monalisa.png"]` |
| `video_path` | List of paths to driving videos | `["inputs/applications/driving/densepose/running.mp4"]` |
| `size` | Image size for processing | `512` |
| `video_type` | Type of video input | `"condition"` |
| `invert_video` | Whether to invert the video sequence | `false` |

```mermaid
graph TD
    subgraph "Input Data Flow"
        SRC["source_image<br>(Appearance Source)"] --> AE["Appearance Encoder"]
        DRV["video_path<br>(Motion Source)"] --> DP["DensePose Processing"]
        
        AE --> |"Identity<br>Information"| AP["Animation Pipeline"]
        DP --> |"Motion<br>Information"| AP
        
        AP --> Result["Generated Animation"]
    end
```

Sources: [configs/prompts/animation.yaml:17-28](), [configs/prompts/animation.yaml:31](), [configs/prompts/animation.yaml:38-39]()

## Animation Sequence Parameters

These parameters control the temporal aspects of the animation sequence.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `L` | Length of temporal context window | `16` |
| `S` | Stride value for temporal processing | `1` |
| `I` | Frame index parameter | `0` |
| `clip` | Clipping parameter | `0` |
| `offset` | Frame offset value | `0` |
| `max_length` | Maximum sequence length (null = use full video) | `null` |

```mermaid
graph LR
    subgraph "Temporal Processing"
        Video["Driving Video"] --> |"Extract<br>Frames"| Frames["Video Frames"]
        Frames --> |"Apply<br>Parameters"| Processed["Processed<br>Sequence"]
        
        subgraph "Parameters"
            L["L: Context Window Length"]
            S["S: Frame Stride"]
            I["I: Frame Index"]
            Offset["offset: Frame Start"]
            MaxLength["max_length: Sequence Limit"]
        end
        
        L --> Processed
        S --> Processed
        I --> Processed
        Offset --> Processed
        MaxLength --> Processed
        
        Processed --> |"Feed to"| TemporalAttention["Temporal<br>Attention"]
    end
```

Sources: [configs/prompts/animation.yaml:32-37]()

## Output Configuration Parameters

These parameters control how the animation results are saved.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `savename` | Custom output filename (null = auto-generated) | `null` |
| `save_individual_videos` | Whether to save individual videos for each input | `false` |
| `inference_config` | Path to additional inference configuration | `"configs/inference/inference.yaml"` |

Sources: [configs/prompts/animation.yaml:9](), [configs/prompts/animation.yaml:30](), [configs/prompts/animation.yaml:40]()

## Parameter Relationships and System Impact

The following diagram illustrates how the animation parameters interact with the different components of the MagicAnimate system:

```mermaid
graph TD
    subgraph "Animation Parameters"
        ModelPaths["Model Path Parameters"]
        DiffParams["Diffusion Parameters"]
        InputParams["Input Parameters"]
        SeqParams["Sequence Parameters"]
        OutParams["Output Parameters"]
    end
    
    subgraph "Pipeline Components"
        AppearanceEncoder["pretrained_appearance_encoder_path<br>(Appearance Encoder)"]
        ControlNet["pretrained_controlnet_path<br>(DensePose ControlNet)"]
        SD["pretrained_model_path<br>(Stable Diffusion)"]
        VAE["pretrained_vae_path<br>(VAE)"]
        TempAttn["motion_module<br>(Temporal Attention)"]
    end
    
    subgraph "Process Parameters"
        Steps["steps"]
        Scale["guidance_scale"]
        Seed["seed"]
        Fusion["fusion_blocks"]
        Size["size"]
        Context["L (Context Length)"]
    end
    
    ModelPaths --> AppearanceEncoder
    ModelPaths --> ControlNet
    ModelPaths --> SD
    ModelPaths --> VAE
    ModelPaths --> TempAttn
    
    DiffParams --> Steps
    DiffParams --> Scale
    DiffParams --> Seed
    DiffParams --> Fusion
    
    InputParams --> |"Defines"| Sources["Source Images & Videos"]
    InputParams --> Size
    
    SeqParams --> Context
    SeqParams --> |"Controls"| FrameSelection["Frame Selection & Processing"]
    
    Sources --> Animation["Animation Process"]
    FrameSelection --> Animation
    
    AppearanceEncoder --> Animation
    ControlNet --> Animation
    SD --> Animation
    VAE --> Animation
    TempAttn --> Animation
    
    Steps --> Animation
    Scale --> Animation
    Seed --> Animation
    Fusion --> Animation
    Size --> Animation
    Context --> Animation
    
    Animation --> Output["Animation Result"]
    OutParams --> |"Configures"| Output
```

Sources: [configs/prompts/animation.yaml:1-40]()

## Using Animation Parameters

The animation parameters can be specified in the `animation.yaml` configuration file. For typical usage, you will need to:

1. Set the paths to the pre-trained models
2. Specify your source image(s) and driving video(s)
3. Adjust diffusion parameters if needed
4. Configure output settings

For most users, the default values for advanced parameters will work well. Experienced users may want to experiment with parameters like `fusion_blocks`, `L`, and `guidance_scale` to achieve different effects in the generated animations.

Sources: [configs/prompts/animation.yaml:1-40]()

---

# Page: Inference Settings

# Inference Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/inference/inference.yaml](configs/inference/inference.yaml)

</details>



This page documents the advanced inference settings in MagicAnimate that control the behavior of the diffusion model during animation generation. These settings determine how the system processes temporal information, handles noise scheduling, and ultimately affect both the quality and performance of the generated animations. For information about general animation parameters, see [Animation Parameters](#5.1).

## Overview of Inference Configuration

The inference settings in MagicAnimate are controlled through a YAML configuration file that defines parameters for two key components:

1. UNet model behavior - specifically the temporal aspects and motion module settings
2. Noise scheduler behavior - controlling the diffusion process parameters

```mermaid
flowchart TD
    subgraph "Inference Configuration"
        IC["inference.yaml"]
    end
    
    subgraph "Components Affected"
        UM["UNet Model Settings"]
        MM["Motion Module Configuration"]
        NS["Noise Scheduler Parameters"]
    end
    
    subgraph "Animation Pipeline Effects"
        TA["Temporal Attention"]
        CA["Cross-Frame Attention"]
        DP["Diffusion Process"]
    end
    
    IC --> UM
    IC --> NS
    UM --> MM
    MM --> TA
    MM --> CA
    NS --> DP
```

**Diagram: Inference Configuration Relationships**

Sources: [configs/inference/inference.yaml:1-22]()

## UNet Additional Settings

The UNet model in MagicAnimate can be configured with several additional parameters that control how it processes temporal information across frames.

### Temporal Attention Controls

These settings determine how the model relates information between frames:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `unet_use_cross_frame_attention` | `false` | Enables attention between different frames |
| `unet_use_temporal_attention` | `false` | Activates dedicated temporal attention mechanisms |
| `use_motion_module` | `true` | Toggles the use of the motion module for temporal consistency |

### Motion Module Configuration

The motion module is responsible for maintaining temporal consistency across animation frames:

```mermaid
flowchart TD
    subgraph "Motion Module Settings"
        MM["Motion Module<br>(type: Vanilla)"]
        
        subgraph "Resolution Levels"
            R1["Resolution 1"]
            R2["Resolution 2"]
            R4["Resolution 4"]
            R8["Resolution 8"]
        end
        
        subgraph "Block Settings"
            MB["Mid Block<br>(Disabled)"]
            DO["Decoder Only<br>(Disabled)"]
        end
        
        subgraph "Attention Configuration"
            AH["Attention Heads: 8"]
            TB["Transformer Blocks: 1"]
            PE["Position Encoding<br>(Max Length: 24)"]
            
            subgraph "Attention Block Types"
                TS1["Temporal_Self"]
                TS2["Temporal_Self"]
            end
        end
    end
    
    MM --> R1
    MM --> R2
    MM --> R4
    MM --> R8
    MM --> MB
    MM --> DO
    MM --> AH
    MM --> TB
    MM --> PE
    PE --> TS1
    PE --> TS2
```

**Diagram: Motion Module Configuration Structure**

Sources: [configs/inference/inference.yaml:3-22]()

The key settings for the motion module include:

- **Resolutions**: Controls at which feature map resolutions the motion module operates (1, 2, 4, and 8)
- **Block Settings**: Determines which parts of the UNet use the motion module
- **Module Type**: Specifies the motion module architecture variant (default: "Vanilla")
- **Attention Configuration**:
  - Number of attention heads: 8
  - Number of transformer blocks: 1
  - Attention block types: "Temporal_Self"
  - Position encoding parameters for temporal sequences

These settings directly impact how effectively the system maintains consistency between frames while balancing computational requirements.

Sources: [configs/inference/inference.yaml:4-21]()

## Noise Scheduler Settings

The noise scheduler controls the diffusion process that generates the animation frames:

```mermaid
flowchart LR
    subgraph "Noise Scheduler Parameters"
        BS["beta_start: 0.00085"]
        BE["beta_end: 0.012"]
        BSC["beta_schedule: linear"]
    end
    
    subgraph "Diffusion Process"
        NP["Noise Prediction"]
        DS["Denoising Steps"]
        SR["Sampling Rate"]
    end
    
    BS --> NP
    BE --> NP
    BSC --> DS
    BSC --> SR
```

**Diagram: Noise Scheduler Parameter Effects**

Sources: [configs/inference/inference.yaml:23-26]()

The noise scheduler has the following configurable parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `beta_start` | `0.00085` | Initial noise level for the diffusion process |
| `beta_end` | `0.012` | Final noise level for the diffusion process |
| `beta_schedule` | `"linear"` | The scheduling function for noise levels between steps |

These parameters affect the stability and quality of the diffusion process. The beta values determine the noise variance at different points in the diffusion process, while the schedule controls how these values change between timesteps.

Sources: [configs/inference/inference.yaml:23-26]()

## Configuration Impact on Animation Quality and Performance

The inference settings create important trade-offs between animation quality and computational performance:

### Quality Effects

- **Temporal Attention**: When enabled, improves consistency between frames but increases memory usage
- **Motion Module Resolutions**: Higher resolution coverage improves detail consistency but requires more computation
- **Noise Scheduler Parameters**: Affects the smoothness of transitions and detail preservation

### Performance Effects

- **Motion Module Configuration**: More attention heads and transformer blocks increase quality but slow down inference
- **Position Encoding Max Length**: Longer sequences allow more temporal context but consume more memory
- **Resolution Settings**: Higher resolutions improve quality but significantly increase memory requirements and processing time

```mermaid
graph TD
    subgraph "Inference Settings"
        direction LR
        TS["Temporal Settings"]
        NS["Noise Scheduler"]
    end
    
    subgraph "Quality Metrics"
        IC["Temporal Consistency"]
        DR["Detail Retention"]
        FM["Frame-to-frame Motion"]
    end
    
    subgraph "Performance Metrics"
        MT["Processing Time"]
        MU["Memory Usage"]
        BC["Batch Capability"]
    end
    
    TS -->|"Improves"| IC
    TS -->|"Affects"| FM
    TS -->|"Increases"| MT
    TS -->|"Increases"| MU
    
    NS -->|"Affects"| DR
    NS -->|"Affects"| IC
    NS -->|"Minor impact on"| MT
```

**Diagram: Quality and Performance Impact of Inference Settings**

Sources: [configs/inference/inference.yaml:1-26]()

## Modifying Inference Settings

The inference settings are defined in the configuration file located at `configs/inference/inference.yaml`. To modify these settings:

1. Edit the YAML file directly to adjust parameters
2. Ensure the modified configuration is used when running the animation pipeline
3. For the web interface, the configuration is loaded automatically
4. For CLI usage, specify the configuration file path if using a custom one

When adjusting these settings, it's important to note that some combinations may lead to increased memory requirements that could exceed your hardware capabilities, especially when working with longer animations or higher resolution source material.

Sources: [configs/inference/inference.yaml:1-26]()

---

# Page: Technical Details

# Technical Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/inference/inference.yaml](configs/inference/inference.yaml)
- [demo/animate.py](demo/animate.py)

</details>



This page provides an in-depth technical explanation of MagicAnimate's internal architecture and implementation. It covers the core technical components, their interactions, and the key algorithms that enable temporally consistent human image animation. For information on how to use the system, see [Usage](#3), and for configuration details, see [Configuration](#5).

## 6.1 Animation Pipeline

The animation pipeline is the central orchestration system that processes source images and motion sequences to produce temporally consistent animations.

```mermaid
flowchart TD
    subgraph "AnimationPipeline"
        direction LR
        Init["Pipeline Initialization"]
        Encode["Source Image Encoding"]
        Control["DensePose Processing"]
        Diffusion["Diffusion Process"]
        Decode["Latent Decoding"]
        
        Init --> Encode
        Encode --> Control
        Control --> Diffusion
        Diffusion --> Decode
    end
    
    subgraph "Inputs"
        SI["Source Image"] --> Encode
        MC["Motion Control<br>(DensePose Sequence)"] --> Control
        Prompt["Text Prompt<br>(Optional)"] --> Diffusion
    end
    
    subgraph "Models"
        AE["AppearanceEncoderModel"] --> Encode
        CN["ControlNetModel"] --> Control
        UN["UNet3DConditionModel"] --> Diffusion
        TE["CLIPTextModel"] --> Diffusion
        VA["AutoencoderKL (VAE)"] --> Decode
    end
    
    subgraph "Parameters"
        Seed["Random Seed"]
        Steps["Diffusion Steps"]
        GScale["Guidance Scale"]
        
        Seed --> Diffusion
        Steps --> Diffusion
        GScale --> Diffusion
    end
    
    Diffusion --> Latents["Latent Representations"]
    Latents --> Decode
    Decode --> Animation["Final Animation"]
```

The `AnimationPipeline` class implements the main pipeline logic, coordinating multiple diffusion models to generate animations. It's initialized with several key components and follows these processing stages:

1. **Initialization**: Loading and configuring all required models
2. **Source Image Encoding**: Converting the source image into appearance embeddings
3. **Motion Control Processing**: Processing DensePose motion sequence for structural guidance
4. **Diffusion Process**: Running the denoising diffusion process with temporal attention
5. **Latent Decoding**: Converting latent representations to final animation frames

Sources: [demo/animate.py:83-89](), [magicanimate/pipelines/pipeline_animation.py]()

## 6.2 Core Models

MagicAnimate consists of several specialized model components that work together to create temporally consistent animations while preserving the source image appearance.

### 6.2.1 Appearance Encoder

The Appearance Encoder extracts visual features from the source image to ensure the animation maintains the same appearance characteristics.

```mermaid
flowchart LR
    SI["Source Image"] --> AE["AppearanceEncoderModel"]
    AE --> AE_Attn["Reference Attention Control<br>(Writer Mode)"]
    AE_Attn --> Embeddings["Appearance Embeddings"]
    
    subgraph "ReferenceAttentionControl"
        FeatExtract["Feature Extraction"]
        AttnWrite["Attention Writing"]
        FusionBlks["Fusion Blocks<br>(mid+up)"]
        
        FeatExtract --> AttnWrite
        AttnWrite --> FusionBlks
    end
    
    AE_Attn --> FeatExtract
```

The `AppearanceEncoderModel` captures the visual details of the source image through a specialized encoder. It works in conjunction with a `ReferenceAttentionControl` module in "write" mode, which stores the appearance information to be later used by the UNet model.

Key technical aspects:
- Processes source images through a specialized encoder architecture 
- Produces appearance embeddings that capture the visual style and details
- Uses fusion blocks that align with the UNet architecture for effective feature transfer

Sources: [demo/animate.py:64-65](), [magicanimate/models/appearance_encoder.py]()

### 6.2.2 DensePose ControlNet

The DensePose ControlNet provides structural guidance based on human pose information from the driving video.

```mermaid
flowchart LR
    DP["DensePose Sequence"] --> Preprocess["Frame Preprocessing"]
    Preprocess --> CN["ControlNetModel"]
    CN --> CondEmb["Conditioning Embeddings"]
    CondEmb --> UNet["UNet3DConditionModel"]
    
    subgraph "ControlNet Processing"
        Encoder["Encoder Blocks"]
        MidBlock["Middle Block"]
        CondProj["Conditioning Projection"]
        
        Encoder --> MidBlock
        MidBlock --> CondProj
    end
    
    CN --> Encoder
```

The `ControlNetModel` takes DensePose sequences that represent human pose information and generates conditioning signals for the UNet. This enables precise control over the human figure's pose and motion in the generated animation.

Key technical aspects:
- Processes DensePose representations through a specialized encoder 
- Produces conditioning signals that are injected into the UNet
- Ensures the generated animation follows the motion pattern from the driving video

Sources: [demo/animate.py:73](), [magicanimate/models/controlnet.py]()

### 6.2.3 UNet with Temporal Attention

The core generative model is a 3D UNet with specialized temporal attention mechanisms that ensure frame-to-frame consistency.

```mermaid
flowchart TD
    subgraph "UNet3DConditionModel"
        EncoderBlocks["Encoder Blocks"]
        MiddleBlock["Middle Block"]
        DecoderBlocks["Decoder Blocks"]
        
        EncoderBlocks --> MiddleBlock
        MiddleBlock --> DecoderBlocks
        
        subgraph "Temporal Components"
            MotionModules["Motion Modules"]
            TemporalAttention["Temporal_Self Attention"]
            PositionEncoding["Temporal Position Encoding"]
            
            MotionModules --> TemporalAttention
            TemporalAttention --> PositionEncoding
        end
        
        subgraph "Reference Components"
            RAC["Reference Attention Control<br>(Reader Mode)"]
            AttnRead["Attention Reading"]
            AppFeatureFusion["Appearance Feature Fusion"]
            
            RAC --> AttnRead
            AttnRead --> AppFeatureFusion
        end
    end
    
    CNEmbed["ControlNet Embeddings"] --> EncoderBlocks
    AppEmbed["Appearance Embeddings"] --> RAC
    Noise["Initial Noise"] --> EncoderBlocks
    
    DecoderBlocks --> Latents["Output Latents"]
```

The `UNet3DConditionModel` is an extension of a 2D UNet model with added temporal dimensions and attention mechanisms. It incorporates several key technical components:

1. **Motion Modules**: Process temporal information across frames
2. **Temporal Self-Attention**: Ensures consistency between frames
3. **Reference Attention Control**: Reads appearance features from the source image and incorporates them into the generation process

Key configuration parameters:
- Temporal position encoding with maximum length of 24 frames
- 8 attention heads in temporal transformers
- Motion modules applied at resolutions 1, 2, 4, and 8

Sources: [demo/animate.py:60-63](), [configs/inference/inference.yaml:1-21](), [magicanimate/models/unet_controlnet.py](), [magicanimate/models/mutual_self_attention.py]()

## 6.3 Temporal Consistency

Maintaining temporal consistency across animation frames is a core technical challenge addressed by MagicAnimate through specialized attention mechanisms and motion modules.

```mermaid
flowchart LR
    subgraph "Temporal Consistency System"
        MotionModule["Motion Module"]
        TSA["Temporal Self Attention"]
        TPE["Temporal Position Encoding"]
        TF["Temporal Transformer Blocks"]
    end
    
    subgraph "Configuration Parameters"
        AttentionHeads["8 Attention Heads"]
        TransformerBlocks["1 Transformer Block per Resolution"]
        PositionEncodingMaxLen["Position Encoding Max Length: 24"]
    end
    
    MotionModule --> TSA
    TSA --> TPE
    TPE --> TF
    
    AttentionHeads --> TSA
    TransformerBlocks --> TF
    PositionEncodingMaxLen --> TPE
    
    F1["Frame t-1"] --> TSA
    F2["Frame t"] --> TSA
    F3["Frame t+1"] --> TSA
    
    TF --> ConsistentFrames["Temporally Consistent Frames"]
```

The temporal consistency system consists of multiple interacting components:

1. **Motion Modules**: These are injected at different resolution levels in the UNet (1, 2, 4, and 8) to process temporal information at different scales.

2. **Temporal Self-Attention**: This mechanism allows each frame to attend to other frames in the sequence, ensuring consistency in both appearance and motion.

3. **Temporal Position Encoding**: Provides information about the relative position of each frame in the sequence, helping to maintain proper temporal relationships.

Key technical details:
- Frames are processed in chunks of length L (defined in the configuration)
- The system pads sequences to ensure they align with this chunk size
- Temporal attention is applied in transformer blocks with 8 attention heads

Sources: [configs/inference/inference.yaml:1-21](), [demo/animate.py:124]()

## 6.4 Inference Process

The inference process is the end-to-end workflow that takes source images and motion sequences and produces the final animation.

```mermaid
sequenceDiagram
    participant User
    participant Pipeline as AnimationPipeline
    participant AE as AppearanceEncoder
    participant RAC_W as ReferenceControl(Writer)
    participant RAC_R as ReferenceControl(Reader)
    participant CN as ControlNet
    participant UNet as UNet3DModel
    participant VAE as AutoencoderKL
    
    User->>Pipeline: source_image, motion_sequence, parameters
    
    Pipeline->>AE: Process source_image
    AE->>RAC_W: Write appearance features
    
    Pipeline->>CN: Process motion_sequence
    CN->>Pipeline: Return control embeddings
    
    Pipeline->>UNet: Initialize with noise and parameters
    
    loop For each diffusion step
        UNet->>RAC_R: Read appearance features
        UNet->>UNet: Apply temporal attention
        UNet->>UNet: Denoise with control guidance
    end
    
    UNet->>Pipeline: Return latent representations
    Pipeline->>VAE: Decode latents
    VAE->>Pipeline: Return video frames
    Pipeline->>User: Return final animation
```

The inference process implemented in `animate.py` follows these technical steps:

1. **Initialization**:
   - Models are loaded and configured
   - Random seed is set for reproducibility (if specified)

2. **Input Processing**:
   - Source image is resized to target resolution
   - Motion sequence (DensePose video) is loaded and processed
   - Sequences are padded to match the required chunk size (L)

3. **Pipeline Execution**:
   - The appearance encoder processes the source image
   - The reference control writer captures appearance features
   - The UNet with temporal attention performs the denoising diffusion process
   - The reference control reader incorporates appearance features
   - The VAE decoder generates the final frames

4. **Output Generation**:
   - Animation frames are combined with source and control visualizations
   - Final video is saved to the output directory

Key parameters:
- `num_inference_steps`: Controls the denoising step count (affects quality and speed)
- `guidance_scale`: Controls how closely the generation follows the conditioning
- `video_length`: Determines the length of the generated animation

Sources: [demo/animate.py:128-194]()

## 6.5 Memory Optimization

MagicAnimate implements several memory optimization techniques to enable animation generation on consumer-grade hardware:

1. **Mixed Precision**: All models operate in `torch.float16` for reduced memory usage
2. **XFormers Memory Efficient Attention**: Applied to all attention mechanisms
3. **Chunked Processing**: Videos are processed in chunks of length L
4. **Distributed Processing Option**: Support for multi-GPU execution

Key implementation details:
- Models are explicitly converted to half-precision (float16)
- XFormers efficient attention is enabled on UNet, AppearanceEncoder, and ControlNet
- Sequences longer than the chunk size L are padded and processed in pieces

Sources: [demo/animate.py:75-81]()

## 6.6 Scheduler Configuration

The diffusion process is controlled by a noise scheduler with specific parameters:

```mermaid
flowchart LR
    subgraph "DDIM Scheduler"
        BS["beta_start: 0.00085"]
        BE["beta_end: 0.012"]
        BSch["beta_schedule: linear"]
    end
    
    BS --> NS["Noise Schedule"]
    BE --> NS
    BSch --> NS
    
    NS --> DP["Diffusion Process"]
    Steps["num_inference_steps"] --> DP
    
    DP --> Denoised["Denoised Latents"]
```

The default scheduler is a DDIM (Denoising Diffusion Implicit Model) scheduler with the following parameters:
- `beta_start`: 0.00085
- `beta_end`: 0.012
- `beta_schedule`: "linear"

This scheduler configuration balances generation quality and speed for animation tasks.

Sources: [configs/inference/inference.yaml:23-26](), [demo/animate.py:86-88]()

---

# Page: Animation Pipeline

# Animation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/animate.py](demo/animate.py)

</details>



The Animation Pipeline is the core processing system in MagicAnimate that transforms a source image and motion sequence into a temporally consistent animation. This document explains the architecture, components, and processes that make up the animation generation pipeline. For information about core models used within the pipeline, see [Core Models](#6.2), and for details on temporal consistency mechanisms, see [Temporal Consistency](#6.3).

## Pipeline Architecture

The Animation Pipeline integrates multiple specialized components to generate high-quality animations while preserving the appearance of the source image and following the motion of the driving sequence.

```mermaid
flowchart TD
    subgraph "AnimationPipeline"
        direction TB
        
        subgraph "Inputs"
            SI["Source Image"]
            DV["DensePose Motion Sequence"]
            P["Prompt (optional)"]
            NP["Negative Prompt (optional)"]
        end
        
        subgraph "Encoding Components"
            AE["AppearanceEncoderModel"]
            TE["CLIPTextModel"]
            TK["CLIPTokenizer"]
        end
        
        subgraph "Control Components"
            CN["ControlNetModel"]
            RCW["ReferenceAttentionControl (Writer)"]
            RCR["ReferenceAttentionControl (Reader)"]
        end
        
        subgraph "Core Diffusion"
            UNET["UNet3DConditionModel"]
            SCH["DDIMScheduler"]
        end
        
        subgraph "Decoding Components"
            VAE["AutoencoderKL"]
        end
        
        subgraph "Output"
            Animation["Animation Result"]
        end
        
        SI --> AE
        DV --> CN
        P --> TK --> TE
        
        AE --> RCW
        RCW --> RCR
        
        CN --> UNET
        TE --> UNET
        RCR --> UNET
        
        UNET --> VAE
        SCH --> UNET
        
        VAE --> Animation
    end
```

Sources: [demo/animate.py:83-89](), [README.md]()

## Animation Process Flow

The animation generation process involves several stages that transform the input data into the final animation:

```mermaid
sequenceDiagram
    participant SI as "Source Image"
    participant DV as "DensePose Video"
    participant AE as "Appearance Encoder"
    participant CN as "ControlNet"
    participant DM as "Diffusion Model"
    participant VAE as "VAE Decoder"
    participant OUT as "Animation Output"
    
    SI->>AE: Encode appearance features
    DV->>CN: Process motion guidance
    
    AE->>DM: Transfer appearance features via Reference Attention
    CN->>DM: Provide motion control signals
    
    Note over DM: Iterative diffusion steps
    
    loop For each diffusion step
        DM->>DM: Apply temporal attention
        DM->>DM: Denoise with guidance
    end
    
    DM->>VAE: Send latent representation
    VAE->>OUT: Decode to pixel space
```

Sources: [demo/animate.py:157-172]()

## Key Components

The Animation Pipeline consists of several key components that work together to generate animations:

### 1. Appearance Encoder

The Appearance Encoder extracts visual features from the source image that define the subject's appearance, which should be preserved in the animation.

```python
appearance_encoder = AppearanceEncoderModel.from_pretrained(config.pretrained_appearance_encoder_path)
```

Sources: [demo/animate.py:64]()

### 2. Reference Attention Control

This component enables the transfer of appearance information from the source image to the animation frames:

- **Writer**: Captures appearance features from the source image
- **Reader**: Applies these features during the generation process

```python
reference_control_writer = ReferenceAttentionControl(appearance_encoder, do_classifier_free_guidance=True, mode='write', fusion_blocks=config.fusion_blocks)
reference_control_reader = ReferenceAttentionControl(unet, do_classifier_free_guidance=True, mode='read', fusion_blocks=config.fusion_blocks)
```

Sources: [demo/animate.py:65-66]()

### 3. ControlNet

The ControlNet provides structural guidance based on the DensePose representations from the driving video:

```python
controlnet = ControlNetModel.from_pretrained(config.pretrained_controlnet_path)
```

Sources: [demo/animate.py:73]()

### 4. UNet with Motion Modules

The UNet model is extended with motion modules to handle the temporal dimension of video generation:

```python
unet = UNet3DConditionModel.from_pretrained_2d(config.pretrained_model_path, subfolder="unet", unet_additional_kwargs=OmegaConf.to_container(inference_config.unet_additional_kwargs))
```

Sources: [demo/animate.py:61-63]()

### 5. Diffusion Scheduler

The scheduler controls the noise addition and removal during the diffusion process:

```python
scheduler = DDIMScheduler(**OmegaConf.to_container(inference_config.noise_scheduler_kwargs))
```

Sources: [demo/animate.py:87]()

### 6. VAE (Variational Autoencoder)

The VAE handles encoding to and decoding from the latent space:

```python
vae = AutoencoderKL.from_pretrained(config.pretrained_vae_path)
```

Sources: [demo/animate.py:67-70]()

## Animation Generation Process

The animation generation process follows these key stages:

### 1. Input Preparation

- Source image is resized to the target dimensions
- Motion sequence (DensePose video) is loaded and processed
- Optionally, text prompts are tokenized and encoded

Sources: [demo/animate.py:142-149]()

### 2. Appearance Encoding

The source image is encoded to extract appearance features that define the identity and visual characteristics of the subject:

```mermaid
flowchart LR
    SI["Source Image"] --> AE["AppearanceEncoderModel"]
    AE --> RCW["ReferenceAttentionControl(Writer)"]
    RCW --> AF["Appearance Features"]
```

Sources: [demo/animate.py:64-65]()

### 3. Motion Control Processing

The DensePose motion sequence is processed to provide structural guidance:

```mermaid
flowchart LR
    DV["DensePose Video"] --> CN["ControlNetModel"]
    CN --> MS["Motion Structural Guidance"]
```

Sources: [demo/animate.py:73]()

### 4. Diffusion Process

The diffusion process generates the animation through iterative denoising:

1. Random latent noise is generated (optionally with a specific seed)
2. The UNet model with motion modules processes the latents
3. Reference attention applies appearance features
4. ControlNet provides motion guidance
5. Temporal attention ensures frame-to-frame consistency
6. The process iterates for the specified number of steps

```mermaid
flowchart TD
    subgraph "DiffusionProcess"
        RL["Random Latents"] --> DSTEP["Denoising Step"]
        
        subgraph "DSTEP[Denoising Step]"
            direction LR
            MS["Motion Structural Guidance"] --> U["UNet Processing"]
            AF["Appearance Features"] --> RA["Reference Attention"]
            RA --> U
            TA["Temporal Attention"] --> U
        end
        
        DSTEP --> |"Iterative\nProcess"| DSTEP
        DSTEP --> FL["Final Latents"]
    end
```

Sources: [demo/animate.py:157-172]()

### 5. Latent Decoding

The final latent representations are decoded to pixel space using the VAE decoder:

```mermaid
flowchart LR
    FL["Final Latents"] --> VAE["VAE Decoder"]
    VAE --> VF["Video Frames"]
```

Sources: [demo/animate.py:187-192]()

## Pipeline Implementation Details

The `AnimationPipeline` class orchestrates the entire animation generation process:

```python
pipeline = AnimationPipeline(
    vae=vae, 
    text_encoder=text_encoder, 
    tokenizer=tokenizer, 
    unet=unet, 
    controlnet=controlnet,
    scheduler=DDIMScheduler(**OmegaConf.to_container(inference_config.noise_scheduler_kwargs)),
)
```

Key parameters for the animation generation include:

| Parameter | Description |
|-----------|-------------|
| `prompt` | Optional text prompt for guidance |
| `negative_prompt` | Optional negative prompt for classifier-free guidance |
| `num_inference_steps` | Number of diffusion steps to perform |
| `guidance_scale` | Scale for classifier-free guidance |
| `width`, `height` | Dimensions of the output animation |
| `video_length` | Number of frames to generate |
| `controlnet_condition` | DensePose motion sequence |
| `init_latents` | Optional initial latent vectors |
| `generator` | Random number generator for reproducibility |
| `appearance_encoder` | Model for encoding source image |
| `reference_control_writer` | For capturing appearance features |
| `reference_control_reader` | For applying appearance features |
| `source_image` | Reference image for appearance |

Sources: [demo/animate.py:83-89](), [demo/animate.py:157-172]()

## Temporal Consistency Handling

The pipeline maintains temporal consistency between frames through:

1. Motion modules integrated into the UNet architecture
2. Temporal attention mechanisms that consider frame-to-frame relationships
3. DensePose guidance that provides structural continuity

This approach ensures that the generated animation maintains consistent identity and appearance across frames while following the motion of the driving video.

Sources: [demo/animate.py:94-121]()

## Configuration Control

The pipeline behavior is controlled through configuration files:

1. `animation.yaml` - High-level animation parameters
2. `inference.yaml` - Lower-level inference settings

This allows for flexible customization of the animation process without code changes.

Sources: [demo/animate.py:53]()

---

# Page: Core Models

# Core Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/prompts/animation.yaml](configs/prompts/animation.yaml)

</details>



This page documents the key pre-trained and custom models that form the foundation of MagicAnimate's human image animation capabilities. It covers the model architecture, purpose, and interactions between different model components. For information about how these models function within the animation pipeline, see [Animation Pipeline](#6.1).

## Model Overview

MagicAnimate utilizes a combination of pre-trained foundation models and specialized custom components to achieve temporally consistent human image animation.

```mermaid
graph TD
    subgraph "MagicAnimate Core Models"
        subgraph "Foundation Models"
            SD["Stable Diffusion v1.5"]
            VAE["MSE-finetuned VAE"]
        end
        
        subgraph "Custom Components"
            AE["Appearance Encoder"]
            DPCN["DensePose ControlNet"]
            TM["Temporal Attention Module"]
        end
    end
    
    SD --> |"Provides generative<br>diffusion backbone"| Animation
    VAE --> |"Encodes/decodes<br>latent space"| Animation
    AE --> |"Captures source<br>image appearance"| Animation
    DPCN --> |"Controls pose<br>structure"| Animation
    TM --> |"Ensures temporal<br>consistency"| Animation
    
    Animation["Animation Generation"]
```

Sources: [README.md:46-81](), [configs/prompts/animation.yaml:1-8]()

## Foundation Models

MagicAnimate builds upon established diffusion models as its core foundation.

### Stable Diffusion v1.5

Stable Diffusion serves as the primary diffusion model backbone, providing the generative capabilities for image synthesis.

**Components**:
- Text Encoder: Processes text prompts into embeddings
- UNet: Performs the iterative denoising process
- Scheduler: Controls the noise schedule for the diffusion process

**File Structure**:
```
pretrained_models/stable-diffusion-v1-5/
├── scheduler/
│   └── scheduler_config.json
├── text_encoder/
│   ├── config.json
│   └── pytorch_model.bin
├── tokenizer/ (various files)
├── unet/
│   ├── config.json
│   └── diffusion_pytorch_model.bin
└── v1-5-pruned-emaonly.safetensors
```

Sources: [README.md:46-81](), [configs/prompts/animation.yaml:1]()

### MSE-finetuned VAE

The Variational Autoencoder (VAE) handles the encoding and decoding between pixel space and latent space. MagicAnimate uses a Mean Squared Error (MSE) finetuned version for improved reconstruction quality.

**File Structure**:
```
pretrained_models/sd-vae-ft-mse/
├── config.json
└── diffusion_pytorch_model.safetensors
```

Sources: [README.md:47](), [README.md:66-68](), [configs/prompts/animation.yaml:2]()

## MagicAnimate Custom Models

MagicAnimate introduces three specialized model components that extend the foundation models to enable high-quality human animation.

```mermaid
flowchart TD
    subgraph "Input"
        SI["Source Image"]
        DV["Driving Video<br>(DensePose)"]
    end
    
    subgraph "MagicAnimate Custom Models"
        AE["appearanceEncoder<br>(Image Appearance Capture)"]
        DPCN["denseposeControlnet<br>(Pose Structure Control)"]
        TM["temporalAttention<br>(Frame Consistency)"]
    end
    
    subgraph "Diffusion Process"
        UNet["unet<br>(Denoising Backbone)"]
    end
    
    SI --> AE
    DV --> DPCN
    AE --> |"appearance_embeddings"| UNet
    DPCN --> |"control_signal"| UNet
    TM --> |"temporal_context"| UNet
```

Sources: [README.md:57-65](), [configs/prompts/animation.yaml:3-7]()

### Appearance Encoder

The Appearance Encoder extracts visual features from the source image to maintain the subject's appearance throughout the animation.

**Purpose**: Captures the appearance features of the source image subject (clothes, facial features, body characteristics)

**File Structure**:
```
pretrained_models/MagicAnimate/appearance_encoder/
├── diffusion_pytorch_model.safetensors
└── config.json
```

Sources: [README.md:58-60](), [configs/prompts/animation.yaml:4]()

### DensePose ControlNet

The DensePose ControlNet provides structural guidance by interpreting human pose information from the driving video.

**Purpose**: 
- Processes DensePose representations from driving videos
- Provides spatial control signals to the diffusion process
- Maps human pose from the driving video to the source image subject

**File Structure**:
```
pretrained_models/MagicAnimate/densepose_controlnet/
├── diffusion_pytorch_model.safetensors
└── config.json
```

Sources: [README.md:61-63](), [configs/prompts/animation.yaml:3]()

### Temporal Attention Module

The Temporal Attention Module ensures consistency between consecutive animation frames.

**Purpose**:
- Maintains temporal coherence across the generated animation sequence
- Prevents flickering and inconsistencies between frames
- Provides cross-frame attention mechanisms

**File Structure**:
```
pretrained_models/MagicAnimate/temporal_attention/
└── temporal_attention.ckpt
```

Sources: [README.md:64-65](), [configs/prompts/animation.yaml:7]()

## Model Integration Architecture

The following diagram shows how the core models integrate with each other during the animation generation process:

```mermaid
flowchart TB
    subgraph "Input Processing"
        SI["Source Image"] --> AE["Appearance Encoder"]
        DV["Driving Video"] --> DPC["DensePose Extraction"]
        DPC --> DPCN["DensePose ControlNet"]
    end
    
    subgraph "Diffusion Process"
        TE["Text Encoder"] --> UNET
        AE --> |"appearance_embeddings"| FB["Fusion Blocks (midup)"]
        DPCN --> |"control_signal"| FB
        FB --> UNET["UNet"]
        TM["Temporal Attention Module"] --> UNET
        NS["Noise Scheduler"] --> UNET
    end
    
    subgraph "Latent Processing"
        UNET --> |"denoised_latents"| VAE["VAE Decoder"]
        VAE --> OUT["Output Frames"]
    end
    
    PREV["Previous Frame Context"] -.-> TM
```

Sources: [configs/prompts/animation.yaml:1-15]()

## Model Loading and Configuration

Models are configured through YAML files and loaded at runtime. The main configuration file specifies the paths to all required model components:

| Model Component | Configuration Path |
|-----------------|-------------------|
| Stable Diffusion v1.5 | `pretrained_models/stable-diffusion-v1-5` |
| MSE-finetuned VAE | `pretrained_models/sd-vae-ft-mse` |
| DensePose ControlNet | `pretrained_models/MagicAnimate/densepose_controlnet` |
| Appearance Encoder | `pretrained_models/MagicAnimate/appearance_encoder` |
| Temporal Attention | `pretrained_models/MagicAnimate/temporal_attention/temporal_attention.ckpt` |

The fusion method between the Appearance Encoder and DensePose ControlNet is configured through the `fusion_blocks` parameter, which is set to "midup" by default, indicating fusion happens at middle and upsampling blocks of the UNet.

Sources: [configs/prompts/animation.yaml:1-11]()

## Model Inference Parameters

The model inference process is controlled by several key parameters:

| Parameter | Description | Default Value |
|-----------|-------------|--------------|
| `steps` | Number of diffusion steps | 25 |
| `guidance_scale` | Classifier-free guidance scale | 7.5 |
| `seed` | Random seed for reproducibility | [1] |
| `L` | Maximum sequence length | 16 |
| `S` | Frame stride | 1 |

These parameters affect the quality, consistency, and speed of the animation generation process.

Sources: [configs/prompts/animation.yaml:13-15](), [configs/prompts/animation.yaml:31-35]()

## Model Weights Management

MagicAnimate requires downloading pre-trained model weights from Hugging Face:

1. [Stable Diffusion v1.5](https://huggingface.co/runwayml/stable-diffusion-v1-5)
2. [MSE-finetuned VAE](https://huggingface.co/stabilityai/sd-vae-ft-mse)
3. [MagicAnimate checkpoints](https://huggingface.co/zcxu-eric/MagicAnimate)

The codebase expects these models to be organized in a specific directory structure as documented in the installation instructions.

Sources: [README.md:46-81]()

---

# Page: Temporal Consistency

# Temporal Consistency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configs/inference/inference.yaml](configs/inference/inference.yaml)

</details>



## Purpose and Scope

This document explains how MagicAnimate achieves temporal consistency in generated animations. Temporal consistency refers to maintaining visual coherence between consecutive frames, which is essential for creating fluid, realistic animations without flickering, jittering, or jarring transitions. For information about the overall animation pipeline, see [Animation Pipeline](#6.1), and for details on the underlying models, see [Core Models](#6.2).

## Overview of Temporal Consistency in MagicAnimate

MagicAnimate achieves high-quality, temporally consistent human image animations by incorporating specialized mechanisms that maintain coherence across frames during the diffusion process. Unlike single-image generation, animation requires each frame to be visually consistent with its predecessors and successors while following the motion sequence.

```mermaid
flowchart LR
    subgraph "Animation Challenge"
        direction TB
        IC["Identity Consistency<br>(Preserve Source Appearance)"]
        TC["Temporal Consistency<br>(Smooth Frame Transitions)"]
        MC["Motion Consistency<br>(Follow Driving Sequence)"]
    end
    
    subgraph "MagicAnimate Solution"
        direction TB
        AE["Appearance Encoder"]
        TA["Temporal Attention"]
        MM["Motion Module"]
        DP["DensePose Control"]
    end
    
    IC --> AE
    TC --> TA
    MC --> DP
    TA --- MM
```

Sources: [README.md:5-5]()

## Temporal Attention Mechanism

The core of MagicAnimate's temporal consistency is the Temporal Attention mechanism. This specialized module allows the diffusion model to consider information from previously generated frames when creating the next frame, ensuring continuity in appearance and movement.

### Architectural Integration

Temporal Attention is integrated into the diffusion UNet architecture, allowing cross-frame information flow during the denoising process.

```mermaid
flowchart TB
    subgraph "Diffusion Pipeline"
        direction LR
        Input["Input Latents"] --> Denoise["Denoising Process"]
        Denoise --> Output["Output Frame"]
    end
    
    subgraph "UNet with Temporal Components"
        direction TB
        DownBlocks["UNet Downsampling Blocks"]
        MidBlock["UNet Mid Block"]
        UpBlocks["UNet Upsampling Blocks"]
        
        DownBlocks --> MidBlock
        MidBlock --> UpBlocks
        
        subgraph "Motion Module"
            TempSelf1["Temporal_Self<br>Attention Block 1"]
            TempSelf2["Temporal_Self<br>Attention Block 2"]
            PosEnc["Temporal Position<br>Encoding"]
            
            PosEnc --> TempSelf1
            TempSelf1 --> TempSelf2
        end
        
        Motion["Motion Module"] -.-> DownBlocks
        Motion -.-> UpBlocks
    end
    
    Denoise -.-> UNet["UNet with Temporal Attention"]
    UNet -.-> Motion
```

Sources: [configs/inference/inference.yaml:1-22]()

### Temporal Self-Attention Blocks

The temporal attention mechanism uses specialized self-attention blocks that process information along the temporal dimension:

1. **Temporal_Self attention blocks**: Allow each frame to attend to other frames in the sequence
2. **Temporal position encoding**: Provides context about the frame's position in the sequence
3. **Attention heads**: Multiple attention heads (default: 8) allow the model to focus on different aspects of temporal relationships

Sources: [configs/inference/inference.yaml:13-21]()

## Motion Module Implementation

The Motion Module works alongside the Temporal Attention mechanism to handle the temporal dynamics of the animation.

```mermaid
flowchart TB
    subgraph "Motion Module Structure"
        PosEnc["Temporal Position Encoding<br>(max_len: 24)"]
        
        subgraph "Transformer Blocks"
            TB1["Transformer Block 1"]
            
            subgraph "Attention Types"
                TS1["Temporal_Self<br>Attention"]
                TS2["Temporal_Self<br>Attention"]
            end
            
            TB1 --> TS1
            TS1 --> TS2
        end
        
        PosEnc --> TB1
    end
    
    subgraph "Integration Points"
        R1["Resolution 1"]
        R2["Resolution 2"] 
        R4["Resolution 4"]
        R8["Resolution 8"]
    end
    
    Motion["Motion Module"] --> R1
    Motion --> R2
    Motion --> R4
    Motion --> R8
    
    Motion -.- PosEnc
```

Sources: [configs/inference/inference.yaml:4-21]()

### Key Components

1. **Vanilla Motion Module Type**: The default implementation used in MagicAnimate
2. **Resolution Integration**: Applied at multiple resolution scales (1, 2, 4, and 8)
3. **Transformer Architecture**: Uses transformer blocks with temporal self-attention to model frame-to-frame relationships
4. **Position Encoding**: Temporal position encodings with a maximum sequence length of 24 frames

Sources: [configs/inference/inference.yaml:4-21]()

## Configuration Parameters

The temporal consistency features can be configured through several parameters in the inference configuration file:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `unet_use_temporal_attention` | Enables/disables the temporal attention mechanism | `false` (enabled through Motion Module) |
| `use_motion_module` | Enables/disables the motion module | `true` |
| `motion_module_resolutions` | Resolution scales at which motion module is applied | `[1, 2, 4, 8]` |
| `motion_module_type` | Type of motion module architecture | `Vanilla` |
| `num_attention_heads` | Number of attention heads in temporal attention | `8` |
| `num_transformer_block` | Number of transformer blocks | `1` |
| `attention_block_types` | Types of attention blocks used | `["Temporal_Self", "Temporal_Self"]` |
| `temporal_position_encoding` | Whether to use temporal position encoding | `true` |
| `temporal_position_encoding_max_len` | Maximum sequence length for position encoding | `24` |
| `temporal_attention_dim_div` | Divisor for attention dimension | `1` |

Sources: [configs/inference/inference.yaml:1-22]()

## Implementation in MagicAnimate

The temporal consistency components are implemented as specialized model files and checkpoints:

```mermaid
flowchart LR
    subgraph "Model Components"
        SD["Stable Diffusion v1-5<br>Base Model"]
        AE["Appearance Encoder<br>/appearance_encoder"]
        CN["DensePose ControlNet<br>/densepose_controlnet"]
        TA["Temporal Attention<br>/temporal_attention"]
    end
    
    subgraph "Animation Process"
        Source["Source Image"]
        Motion["Motion Sequence"]
        Frames["Generated Frames"]
        
        Source --> Encode["Appearance Encoding"]
        Motion --> Control["Motion Control"]
        
        Encode --> Diffusion["Diffusion Process"]
        Control --> Diffusion
        TemporalAttn["Temporal Attention"] --> Diffusion
        
        Diffusion --> Frames
    end
    
    SD --> Diffusion
    AE --> Encode
    CN --> Control
    TA --> TemporalAttn
```

Sources: [README.md:57-65]()

### Checkpoint Structure

The temporal attention mechanism is provided through a dedicated checkpoint file:

- Location: `pretrained_models/MagicAnimate/temporal_attention/temporal_attention.ckpt`
- Integration: Loaded during the animation pipeline initialization and applied during the frame generation process

Sources: [README.md:64-65]()

## Performance Considerations

Temporal consistency processing impacts the performance and resource requirements of the animation process:

1. **Memory Usage**: Temporal attention requires storing and processing multiple frames simultaneously, increasing memory requirements
2. **Computation Time**: The additional cross-frame attention operations increase the computational load
3. **Sequence Length**: Longer sequences require more memory and computation, with a practical limit defined by the temporal position encoding maximum length (24 frames)

For large-scale or long animation sequences, consider using the multi-GPU distributed processing option:

```bash
bash scripts/animate_dist.sh
```

Sources: [README.md:101-104]()

## Usage in Different Interfaces

Both the command-line and Gradio interfaces support temporal consistency features:

1. **Command Line Interface**:
   - Single GPU: `scripts/animate.sh`
   - Multi-GPU: `scripts/animate_dist.sh`

2. **Gradio Web Interface**:
   - Single GPU: `demo.gradio_animate`
   - Multi-GPU: `demo.gradio_animate_dist`

The temporal consistency features are automatically applied in all interfaces, with configuration controlled through the inference settings file.

Sources: [README.md:97-120]()

---

# Page: Advanced Usage

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/animate_dist.py](demo/animate_dist.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This page covers advanced features and techniques for power users who want to leverage MagicAnimate's full capabilities beyond basic animation generation. For standard usage information, please refer to the [Usage](#3) page.

## Multi-GPU Execution

MagicAnimate supports distributed processing across multiple GPUs to significantly speed up animation generation, especially for longer sequences or when processing multiple animations.

### Distributed Architecture

MagicAnimate implements distributed processing using PyTorch's distributed computing capabilities, allowing the animation workload to be split across available GPUs.

```mermaid
flowchart TD
    subgraph "Distributed Processing Flow"
        Input["Input Data<br>(Source Image & Motion Sequence)"]
        CP["Command Processor<br>animate_dist.py"]
        
        subgraph "GPU Workers"
            GPU1["GPU 0<br>(Master Process)"]
            GPU2["GPU 1<br>(Worker Process)"]
            GPUn["GPU n<br>(Worker Process)"]
        end
        
        Output["Animation Output"]
        
        Input --> CP
        CP --> GPU1
        CP --> GPU2
        CP --> GPUn
        GPU1 --> Output
        GPU2 --> Output
        GPUn --> Output
    end
```

Sources: [demo/animate_dist.py:190-216]()

### Command-Line Multi-GPU Execution

To run MagicAnimate with multiple GPUs from the command line, use the `animate_dist.py` script:

```bash
python -m demo.animate_dist \
    --reference_image path/to/reference.png \
    --motion_sequence path/to/motion.mp4 \
    --random_seed 1 \
    --step 25 \
    --guidance_scale 7.5 \
    --save_path path/to/output.mp4 \
    --dist True
```

The `--dist` flag enables distributed processing, automatically using all available GPUs.

Key parameters:
- `--reference_image`: Source image path
- `--motion_sequence`: Motion sequence (DensePose video) path
- `--random_seed`: Seed for reproducibility (default: 1)
- `--step`: Number of sampling steps (default: 25)
- `--guidance_scale`: Controls adherence to the source image (default: 7.5)
- `--save_path`: Output video path
- `--dist`: Enable distributed processing (default: True)

Sources: [demo/animate_dist.py:218-231]()

### Web Interface for Multi-GPU Processing

MagicAnimate provides a Gradio-based web interface for distributed processing that offers the same multi-GPU benefits with a visual interface:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Web Interface<br>gradio_animate_dist.py"
    participant AnimateScript as "Animation Script<br>animate_dist.py"
    participant DistributedSystem as "Distributed System<br>Multiple GPUs"
    
    User->>GradioUI: Upload reference image
    User->>GradioUI: Upload motion sequence
    User->>GradioUI: Set parameters
    User->>GradioUI: Click "Animate"
    GradioUI->>AnimateScript: Execute with parameters
    AnimateScript->>DistributedSystem: Initialize distributed process
    DistributedSystem->>DistributedSystem: Process animation in parallel
    DistributedSystem->>AnimateScript: Return results
    AnimateScript->>GradioUI: Return animation
    GradioUI->>User: Display animation
```

To launch the multi-GPU web interface:

```bash
python -m demo.gradio_animate_dist
```

Sources: [demo/gradio_animate_dist.py:39-118]()

### Distribution Implementation Details

MagicAnimate's distributed processing relies on PyTorch's distributed capabilities using the following key components:

1. **Process Spawning**: The system spawns multiple processes, one per GPU, using `torch.multiprocessing.spawn`
2. **Communication**: Processes communicate via TCP using randomly assigned ports
3. **Work Distribution**: Animation frames are processed in parallel across GPUs
4. **Result Collection**: The master process (rank 0) collects and assembles the final animation

The system automatically handles:
- GPU allocation and initialization
- Inter-process communication
- Load balancing across GPUs
- Result synchronization

Sources: [demo/animate_dist.py:190-216]()

## Performance Optimization

### Batch Size Considerations

When running on multiple GPUs, MagicAnimate automatically divides work across available devices. The system processes animation frames in chunks of size `L` as defined in the configuration file. For optimal performance:

- Increase `L` for GPUs with more VRAM
- Decrease `L` for GPUs with less VRAM
- For heterogeneous GPU setups, set `L` based on the lowest-spec GPU

### Memory Optimization

MagicAnimate uses several memory optimization techniques:

1. **xFormers Optimization**: The system uses xFormers for memory-efficient attention computation
   ```python
   unet.enable_xformers_memory_efficient_attention()
   self.appearance_encoder.enable_xformers_memory_efficient_attention()
   controlnet.enable_xformers_memory_efficient_attention()
   ```

2. **Mixed Precision**: Models are converted to half-precision (FP16) to reduce memory usage
   ```python
   vae.to(torch.float16)
   unet.to(torch.float16)
   text_encoder.to(torch.float16)
   controlnet.to(torch.float16)
   self.appearance_encoder.to(torch.float16)
   ```

Sources: [demo/animate_dist.py:74-82]()

## Advanced Configuration

MagicAnimate uses YAML configuration files to control animation parameters and model loading. The main configuration files are:

1. `configs/prompts/animation.yaml`: Controls model paths and animation parameters
2. `configs/inference.yaml`: Controls inference-specific settings

Advanced users can modify these configurations to:
- Use custom model weights
- Adjust fusion blocks for appearance control
- Modify scheduler parameters
- Change temporal consistency settings

The system loads these configurations through:
```python
config = OmegaConf.load(config)
inference_config = OmegaConf.load(config.inference_config)
```

Sources: [demo/animate_dist.py:50-52]()

## Custom Integration

### API-Like Usage

Advanced users can integrate MagicAnimate into other applications by using the `MagicAnimate` class directly:

```python
from demo.animate_dist import MagicAnimate

# Initialize arguments
args = argparse.Namespace()
args.config = "configs/prompts/animation.yaml"
args.dist = True
args.rank = 0
args.world_size = torch.cuda.device_count()
args.reference_image = "path/to/reference.png"
args.motion_sequence = "path/to/motion.mp4"
args.random_seed = 1
args.step = 25
args.guidance_scale = 7.5
args.save_path = "path/to/output.mp4"

# Initialize and run the animator
animator = MagicAnimate(args)
```

This pattern allows MagicAnimate to be embedded in larger applications or workflow systems.

Sources: [demo/animate_dist.py:42-127]()

## Troubleshooting Multi-GPU Execution

Common issues with distributed processing and their solutions:

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| CUDA out of memory | Input resolution too high or batch size too large | Reduce input image/video size or decrease `L` value in config |
| Process hangs | Communication issue between GPUs | Check that all GPUs are available with `nvidia-smi` and restart |
| Different results across runs | Random seed not set | Explicitly set `--random_seed` to a fixed value |
| GPU underutilization | Uneven work distribution | Ensure video length is divisible by number of GPUs × batch size |
| "NCCL" errors | Network communication issues | Set environment variable `NCCL_DEBUG=INFO` to diagnose |

## License and Attribution

MagicAnimate is released under a custom license from ByteDance that requires attribution and prohibits unauthorized distribution:

```
Copyright 2023 ByteDance and/or its affiliates.
Copyright (2023) MagicAnimate Authors

ByteDance, its affiliates and licensors retain all intellectual
property and proprietary rights in and to this material, related
documentation and any modifications thereto. Any use, reproduction,
disclosure or distribution of this material and related documentation
without an express license agreement from ByteDance or
its affiliates is strictly prohibited.
```

When using MagicAnimate:

1. **Required Attribution**: Cite the original paper "MagicAnimate: Temporally Consistent Human Image Animation using Diffusion Model"
2. **Usage Restrictions**: Commercial use requires explicit permission from ByteDance
3. **Distribution**: Do not redistribute the code or models without permission
4. **Derivative Works**: Modifications must maintain the original license header

For the most up-to-date licensing information, refer to the license headers in the source code and the repository's LICENSE file.

Sources: [demo/animate_dist.py:1-10](), [demo/gradio_animate_dist.py:1-10]()

---

# Page: Multi-GPU Execution

# Multi-GPU Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/animate_dist.py](demo/animate_dist.py)
- [demo/gradio_animate_dist.py](demo/gradio_animate_dist.py)

</details>



This document explains how to use MagicAnimate's distributed processing capabilities to accelerate animation generation across multiple GPUs. Multi-GPU execution significantly reduces processing time for complex animations by distributing the computational workload.

For basic single-GPU usage information, see [Command Line Interface](#3.2) and [Web Interface](#3.1).

## Overview of Multi-GPU Architecture

MagicAnimate implements a distributed execution model that leverages PyTorch's distributed training capabilities to parallelize animation generation across multiple GPUs. This architecture enables users to process multiple animation frames concurrently, resulting in faster overall animation generation.

```mermaid
flowchart TD
    subgraph "User Interface"
        CLI["Command Line Interface<br>scripts/animate_dist.sh"]
        WEB["Web Interface<br>gradio_animate_dist.py"]
    end

    subgraph "Distributed Controller"
        RUN["run() function"]
        SPAWN["torch.multiprocessing.spawn()"]
    end

    subgraph "GPU Workers"
        GPU1["GPU 0 (Rank 0)<br>Primary Worker"]
        GPU2["GPU 1 (Rank 1)"]
        GPU3["GPU 2 (Rank 2)"]
        GPU4["GPU N-1 (Rank N-1)"]
    end

    subgraph "Pipeline Components"
        INIT["distributed_init()"]
        MAIN["distributed_main()"]
        MAGIC["MagicAnimate Class"]
        PRED["predict() Method"]
    end

    CLI --> RUN
    WEB --> RUN
    RUN -- "Distributed Mode<br>(args.dist=True)" --> SPAWN
    SPAWN --> GPU1
    SPAWN --> GPU2
    SPAWN --> GPU3
    SPAWN --> GPU4
    
    GPU1 --> MAIN
    GPU2 --> MAIN
    GPU3 --> MAIN
    GPU4 --> MAIN
    
    MAIN --> INIT
    INIT --> MAGIC
    MAGIC --> PRED
    
    PRED -- "Final Result<br>(Rank 0 Only)" --> OUTPUT["Animation Output"]
```

Sources: [demo/animate_dist.py:190-215]()

## Activation Methods

MagicAnimate provides two ways to activate multi-GPU execution:

### 1. Command Line Interface

The distributed mode can be activated via the command line using the `--dist` flag:

```bash
python -m demo.animate_dist \
  --reference_image <path_to_image> \
  --motion_sequence <path_to_sequence> \
  --random_seed <seed> \
  --step <steps> \
  --guidance_scale <scale> \
  --save_path <output_path> \
  --dist True
```

The `--dist` parameter enables distributed execution. When set to `True`, the system automatically detects available GPUs and distributes the workload accordingly.

Sources: [demo/animate_dist.py:219-230]()

### 2. Web Interface

The Gradio-based web interface for distributed execution is provided through `gradio_animate_dist.py`. This interface allows users to upload a reference image and motion sequence, set animation parameters, and generate animations using multiple GPUs.

```mermaid
flowchart TD
    subgraph "Gradio Web Interface"
        UI["User Interface<br>gradio_animate_dist.py"]
        UPLOAD["Upload Images/Videos"]
        PARAMS["Set Parameters"]
        SUBMIT["Submit Button"]
    end

    subgraph "Backend Processing"
        ANIMATE["animate() function"]
        CMD["Command Execution<br>python -m demo.animate_dist..."]
        BACKEND["animate_dist.py"]
    end

    UI --> UPLOAD
    UI --> PARAMS
    UI --> SUBMIT
    
    SUBMIT -- "Click" --> ANIMATE
    ANIMATE -- "System Call" --> CMD
    CMD --> BACKEND
    BACKEND -- "Process with<br>Multiple GPUs" --> RESULT["Animation Result"]
    RESULT --> UI
```

Sources: [demo/gradio_animate_dist.py:23-37](), [demo/gradio_animate_dist.py:97-101]()

## Implementation Details

### Distributed Initialization

The distributed execution in MagicAnimate is managed through several key components:

1. **Distributed Run Function**: The `run()` function checks if distribution is enabled and if multiple GPUs are available. If conditions are met, it creates a random communication port, sets up a TCP initialization method, and spawns multiple processes.

2. **Process Spawning**: The system uses PyTorch's `torch.multiprocessing.spawn()` to create multiple processes, each assigned to a specific GPU.

3. **GPU Assignment**: Each process runs the `distributed_main()` function, which sets the process rank, assigns a specific GPU, and initializes CUDA for that device.

4. **Distributed Initialization**: The `distributed_init()` function handles the setup of the distributed environment.

5. **Model Distribution**: Each process initializes its own instance of the MagicAnimate pipeline on its assigned GPU.

Sources: [demo/animate_dist.py:200-215](), [demo/animate_dist.py:190-197]()

### Process Coordination

```mermaid
sequenceDiagram
    participant User as "User"
    participant Main as "Main Process"
    participant Rank0 as "GPU 0 (Rank 0)"
    participant Rank1 as "GPU 1 (Rank 1)"
    participant RankN as "GPU N (Rank N-1)"
    
    User->>Main: Initiate animation with --dist=True
    Main->>Main: Check GPU availability
    Main->>Main: Set up TCP communication (random port)
    Main->>Rank0: Spawn process (device_id=0)
    Main->>Rank1: Spawn process (device_id=1)
    Main->>RankN: Spawn process (device_id=N-1)
    
    par Processing on multiple GPUs
        Rank0->>Rank0: Initialize (set_device, distributed_init)
        Rank1->>Rank1: Initialize (set_device, distributed_init)
        RankN->>RankN: Initialize (set_device, distributed_init)
    end
    
    par Animation Pipeline Execution
        Rank0->>Rank0: MagicAnimate(args)
        Rank1->>Rank1: MagicAnimate(args)
        RankN->>RankN: MagicAnimate(args)
    end
    
    par Animation Prediction
        Rank0->>Rank0: predict() with dist_kwargs
        Rank1->>Rank1: predict() with dist_kwargs
        RankN->>RankN: predict() with dist_kwargs
    end
    
    Rank0->>Rank0: Save final animation (rank=0 only)
    Rank0-->>User: Return animation result
```

Sources: [demo/animate_dist.py:129-187](), [demo/animate_dist.py:190-197](), [demo/animate_dist.py:200-215]()

### Result Aggregation

Only the primary worker (Rank 0) saves the final animation output. This is implemented through a rank check in the `predict()` method:

```python
if dist_kwargs.get('rank', 0) == 0:
    # Process and save the final animation result
```

This ensures that only one process handles the final output, avoiding conflicts or duplicated outputs.

Sources: [demo/animate_dist.py:173-187]()

## Requirements and Recommendations

### Hardware Requirements

- Multiple CUDA-compatible GPUs
- Sufficient VRAM on each GPU to handle the animation pipeline
- High-speed interconnect between GPUs (NVLink or PCIe) for optimal performance

### Software Requirements

- PyTorch with CUDA support
- Properly configured GPU drivers
- Sufficient system memory for process coordination

### Performance Considerations

1. **GPU Homogeneity**: For best performance, use identical GPUs for distributed execution
2. **Memory Allocation**: Each GPU needs sufficient memory to load the full model
3. **Scaling Efficiency**: Performance scaling may not be linear with the number of GPUs due to coordination overhead

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|---------------|----------|
| `RuntimeError: CUDA error: device-side assert triggered` | GPU memory exhaustion | Reduce batch size or video resolution |
| Process hanging | Communication issues between GPUs | Check network configuration, try a different port |
| Inconsistent results | Random seed handling across GPUs | Set fixed random seed with `--random_seed` parameter |
| Only one GPU being used despite `--dist=True` | CUDA visibility or environment issues | Check `CUDA_VISIBLE_DEVICES` environment variable |
| `RuntimeError: Address already in use` | Port conflict | Restart the application (it will select a new random port) |

Sources: [demo/animate_dist.py:200-215]()

## Usage Examples

### Command Line Multi-GPU Execution

```bash
python -m demo.animate_dist \
  --reference_image inputs/applications/source_image/monalisa.png \
  --motion_sequence inputs/applications/driving/densepose/running.mp4 \
  --random_seed 42 \
  --step 25 \
  --guidance_scale 7.5 \
  --save_path outputs/animation.mp4 \
  --dist True
```

### Web Interface

To launch the distributed web interface:

```bash
python -m demo.gradio_animate_dist
```

This will start a Gradio server that automatically uses the distributed backend when processing animations.

Sources: [demo/gradio_animate_dist.py:117-118]()

---

# Page: License and Attribution

# License and Attribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This page details the licensing terms, proper attribution requirements, and citation guidelines for using MagicAnimate. Understanding these requirements is essential for any user who plans to use, modify, or distribute this software and its outputs.

## License Overview

MagicAnimate is released under the BSD 3-Clause License, which governs how you can use, modify, and distribute the codebase.

```mermaid
graph TB
    subgraph "MagicAnimate License Structure"
        MA["MagicAnimate Codebase<br>BSD 3-Clause License"]
        
        subgraph "Core Components"
            Code["Source Code"]
            Models["MagicAnimate Models"]
        end
        
        subgraph "External Dependencies"
            SD["StableDiffusion v1.5"]
            VAE["MSE-finetuned VAE"]
        end
        
        MA --> Code
        MA --> Models
        
        Code -.- License["BSD 3-Clause License<br>Requirements"]
        Models -.- License
    end
    
    subgraph "License Requirements"
        Retain["Retain Copyright Notice"]
        Include["Include License in<br>Redistributions"]
        NoEndorse["No Endorsement<br>Without Permission"]
    end
    
    License --> Retain
    License --> Include
    License --> NoEndorse
```

Sources: [LICENSE:1-28]()

### BSD 3-Clause License Terms

The BSD 3-Clause License grants you the following permissions, provided you comply with the conditions:

1. **Redistribution Permission**: You may redistribute and use the source code and binary forms, with or without modification.

2. **Conditions**:
   - All redistributions of source code must retain the copyright notice, the list of conditions, and the disclaimer.
   - Redistributions in binary form must reproduce the copyright notice, conditions, and disclaimer in documentation.
   - Neither the names of the copyright holders nor contributors may be used to endorse or promote derived products without specific permission.

3. **Disclaimer of Warranty**: The software is provided "as is" without warranties of any kind.

Sources: [LICENSE:5-28]()

## Proper Attribution

When using MagicAnimate in your projects, proper attribution is required as specified below.

```mermaid
graph TD
    subgraph "Attribution Requirements"
        User["MagicAnimate User"]
        
        subgraph "Academic Use"
            Paper["Research Paper"]
            Presentation["Conference Presentation"]
            Thesis["Thesis/Dissertation"]
        end
        
        subgraph "Commercial/Public Use"
            Product["Commercial Product"]
            Website["Website or Application"]
            Media["Media Content"]
        end
        
        User --> Paper
        User --> Presentation
        User --> Thesis
        User --> Product
        User --> Website
        User --> Media
        
        Paper --> Citation["BibTeX Citation"]
        Presentation --> Citation
        Thesis --> Citation
        
        Product --> Credit["Credit Notice<br>in Documentation"]
        Website --> Credit
        Media --> Credit
    end
```

Sources: [README.md:125-134]()

### Academic Citation

For academic work using MagicAnimate, please cite the original paper using the following BibTeX entry:

```
@inproceedings{xu2023magicanimate,
    author    = {Xu, Zhongcong and Zhang, Jianfeng and Liew, Jun Hao and Yan, Hanshu and Liu, Jia-Wei and Zhang, Chenxu and Feng, Jiashi and Shou, Mike Zheng},
    title     = {MagicAnimate: Temporally Consistent Human Image Animation using Diffusion Model},
    booktitle = {arXiv},
    year      = {2023}
}
```

Sources: [README.md:127-134]()

### Commercial and Public Use Attribution

For commercial products, websites, applications, or other public use:

1. Include a visible credit notice that mentions:
   - "Powered by MagicAnimate" or "Uses MagicAnimate technology"
   - Link to the MagicAnimate repository (https://github.com/magic-research/magic-animate) when possible

2. Maintain the copyright notice as specified in the BSD 3-Clause License.

## Model Dependencies and Attribution

MagicAnimate relies on several pretrained models, each with its own licensing terms that must be respected.

| Model | Source | License | Attribution Requirements |
|-------|--------|---------|--------------------------|
| StableDiffusion V1.5 | [Hugging Face](https://huggingface.co/runwayml/stable-diffusion-v1-5) | CreativeML OpenRAIL-M | Include license when redistributing |
| MSE-finetuned VAE | [Hugging Face](https://huggingface.co/stabilityai/sd-vae-ft-mse) | CreativeML OpenRAIL-M | Include license when redistributing |
| MagicAnimate Checkpoints | [Hugging Face](https://huggingface.co/zcxu-eric/MagicAnimate) | BSD 3-Clause License | Same as main codebase |

Sources: [README.md:47-50]()

### Dependent Model Usage

When using MagicAnimate with these models, ensure you comply with all licensing terms, particularly:

1. **StableDiffusion V1.5 and MSE-finetuned VAE**: These models are released under the CreativeML OpenRAIL-M license, which has specific requirements regarding harmful use, legal compliance, and attribution.

2. **MagicAnimate Checkpoints**: These follow the same BSD 3-Clause License as the main codebase.

## Usage Restrictions

While MagicAnimate is provided under an open source license, users should be aware of the following restrictions:

1. **No Endorsement**: You cannot use the names of the MagicAnimate team or contributors to endorse or promote products derived from this software without specific written permission.

2. **Ethical Considerations**: Users should follow ethical guidelines when creating human animations, particularly:
   - Obtain appropriate permissions when animating recognizable individuals
   - Avoid creating misleading or deceptive content
   - Respect copyright and personality rights

3. **No Warranty**: The software is provided "as is" without warranties or guarantees of any kind.

Sources: [LICENSE:15-28]()

## Acknowledgements

The MagicAnimate team acknowledges the contributions of:
- AK(@_akhaliq) and the Hugging Face team for help with setting up the online Gradio demo

If you build upon or modify MagicAnimate, consider acknowledging these contributions as well.

Sources: [README.md:122-123]()

## License Compliance Process

```mermaid
flowchart LR
    subgraph "Compliance Process"
        Start["Starting a<br>MagicAnimate Project"]
        Review["Review License<br>Requirements"]
        Download["Download Required<br>Models"]
        Implement["Implement<br>Your Project"]
        AttributeCheck["Check Attribution<br>Requirements"]
        Deploy["Deploy or<br>Publish"]
        
        Start --> Review
        Review --> Download
        Download --> Implement
        Implement --> AttributeCheck
        AttributeCheck --> Deploy
    end
    
    subgraph "Attribution Checklist"
        Copyright["Include<br>Copyright Notice"]
        Citation["Include Academic<br>Citation if Applicable"]
        ModelAttribution["Include Model<br>Attributions"]
        Credit["Add Credit Notice<br>in Documentation"]
    end
    
    AttributeCheck --> Copyright
    AttributeCheck --> Citation
    AttributeCheck --> ModelAttribution
    AttributeCheck --> Credit
```

## Related Documentation

For more information about using MagicAnimate, refer to these related wiki pages:

- For details on installation and environment setup, see [Installation](#2)
- For instructions on setting up the required models, see [Model Setup](#2.2)
- For advanced usage information, see [Advanced Usage](#7)