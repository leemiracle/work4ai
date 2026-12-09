# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

Resemble Enhance is an AI-powered tool designed to improve the overall quality of speech audio. This document provides a high-level introduction to the Resemble Enhance system, explaining its core components, functionality, and architecture. It serves as an entry point to understand what the system does and how its components interact with each other.

For installation instructions, see [Installation and Setup](#2). For in-depth explanation of the system architecture, see [System Architecture](#3).

## What is Resemble Enhance?

Resemble Enhance performs two primary functions:

1. **Denoising**: Separates speech from background noise
2. **Enhancement**: Improves perceptual audio quality by restoring distortions and extending audio bandwidth

The system is trained on high-quality 44.1kHz speech data to ensure optimal results when processing speech recordings.

Sources: [README.md:10-10]()

## System Architecture

The Resemble Enhance system consists of several interconnected components that work together to process and enhance audio. Below is a high-level overview of the architecture:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["CLI\n(resemble-enhance command)"]
        PythonAPI["Python API"]
        WebDemo["Web Demo\n(app.py)"]
    end
    
    subgraph "Core Pipeline"
        Denoiser["Denoiser\n(denoiser.py)"]
        Enhancer["Enhancer\n(enhancer.py)"]
    end
    
    subgraph "Enhancer Components"
        LCFM["LCFM\n(lcfm.py)"]
        CFM["CFM\n(cfm.py)"]
        UnivNet["UnivNet Vocoder"]
        MelSpec["MelSpectrogram"]
    end
    
    subgraph "Model Management"
        ModelLoader["Model Loader"]
        HuggingFace["HuggingFace Repository"]
    end
    
    Input["Input Audio"] --> CLI
    Input --> PythonAPI
    Input --> WebDemo
    
    CLI --> CorePipeline
    PythonAPI --> CorePipeline
    WebDemo --> CorePipeline
    
    CorePipeline --> Denoiser
    Denoiser --> Enhancer
    
    Enhancer --> LCFM
    LCFM --> CFM
    Enhancer --> UnivNet
    Enhancer --> MelSpec
    
    CorePipeline --> ModelLoader
    ModelLoader <--> HuggingFace
    
    Enhancer --> Output["Enhanced Audio"]
```

Sources: [README.md:10-10]()

## Data Flow During Inference

The following diagram illustrates how audio data flows through the system during inference:

```mermaid
flowchart TD
    Input["Input Audio"] --> AudioLoader["load_audio()"]
    AudioLoader --> AudioWaveform["Audio Waveform\n(torch.Tensor)"]
    
    subgraph "Denoising Phase"
        AudioWaveform --> |"If denoise_only=True\nor enhance=True"| Denoiser["Denoiser.forward()"]
        Denoiser --> DenoisedAudio["Denoised Audio"]
    end
    
    subgraph "Enhancement Phase"
        DenoisedAudio --> |"If enhance=True"| MelConverter["to_mel()"]
        MelConverter --> MelSpec["Mel-Spectrogram"]
        
        MelSpec --> LCFM["LCFM.forward()"]
        LCFM --> CFM["CFM.sample()"]
        CFM --> EnhancedMel["Enhanced Mel-Spectrogram"]
        
        EnhancedMel --> Vocoder["UnivNet.forward()"]
        Vocoder --> EnhancedAudio["Enhanced Audio"]
    end
    
    DenoisedAudio --> |"If denoise_only=True"| Output["Output Audio"]
    EnhancedAudio --> |"If enhance=True"| Output
    
    subgraph "Configuration Parameters"
        ConfigParams["nfe, solver, lambd, tau"]
    end
    
    ConfigParams -.-> CFM
```

Sources: [README.md:28-38]()

## Core Components

### Denoiser

The denoiser module separates speech from background noise. It can be used independently (with `--denoise_only` flag) or as the first stage in the full enhancement pipeline.

### Enhancer

The enhancer module improves the perceptual quality of the audio using advanced deep learning techniques. It consists of several key components:

1. **Latent Conditional Flow Matching (LCFM)**: The core algorithm that powers the enhancement process
2. **Conditional Flow Matching (CFM)**: Implements the sampling and loss computation for the LCFM
3. **UnivNet Vocoder**: Converts processed mel-spectrograms back to waveforms
4. **MelSpectrogram Converter**: Transforms audio waveforms to and from mel-spectrograms

The enhancer applies sophisticated techniques to:
- Restore audio distortions
- Extend audio bandwidth
- Improve overall perceptual quality

Sources: [README.md:10-10]()

## Component Relationships

The following diagram shows the relationships between the key classes in the system:

```mermaid
classDiagram
    class Enhancer {
        +HParams hp
        +LCFM lcfm
        +MelSpectrogram mel_fn
        +UnivNet vocoder
        +Denoiser denoiser
        +forward()
        +to_mel()
        +configure()
    }
    
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +forward()
    }
    
    class CFM {
        -Solver solver
        +sample()
        +compute_losses()
    }
    
    class Solver {
        -method
        -nfe
        +solve()
    }
    
    class Denoiser {
        +forward()
    }
    
    Enhancer *-- LCFM : contains
    Enhancer *-- UnivNet : contains
    Enhancer *-- Denoiser : contains
    LCFM *-- CFM : contains
    CFM *-- Solver : uses
```

Sources: [README.md:68-91]()

## Usage Methods

Resemble Enhance can be used in several ways:

### Command Line Interface

```
resemble-enhance in_dir out_dir           # Full enhancement
resemble-enhance in_dir out_dir --denoise_only  # Denoising only
```

### Web Demo

A web-based interface built with Gradio is available for interactive use:
```
python app.py
```

### Python API

The system can also be used programmatically through its Python API.

Sources: [README.md:12-46]()

## Training

Resemble Enhance can be trained on custom data. The training process consists of multiple stages:

1. **Denoiser Warmup** (optional but recommended)
2. **Enhancer Stage 1**: Training the autoencoder and vocoder
3. **Enhancer Stage 2**: Training the latent conditional flow matching model

Each stage has its own configuration file and training script.

Sources: [README.md:48-91]()

## Data Requirements

Training the system requires three types of datasets:

1. **Foreground speech**: Clean speech recordings
2. **Background non-speech**: Noise recordings 
3. **Room Impulse Response (RIR)**: Used for audio augmentation

Sources: [README.md:50-65]()

## Pre-trained Models

Pre-trained models are automatically downloaded from the Hugging Face model repository when needed, simplifying the setup process for users.

Sources: [README.md:14-26]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages.txt](packages.txt)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document details how to install and set up the Resemble Enhance system - a speech denoising and enhancement tool that improves audio quality using AI. For information about using the system after installation, see [Command Line Interface](#5), and for understanding the architecture, see [System Architecture](#3).

## System Requirements

### Hardware Requirements
- **Recommended**: CUDA-compatible GPU with at least 4GB VRAM
- **Minimum**: Multi-core CPU (processing will be slower)

### Software Requirements
- **Operating System**: Linux, macOS, or Windows
- **Python**: Version 3.10 or higher
- **System Libraries**: libsox-dev (audio processing)

Sources: [setup.py:38](), [packages.txt:1]()

## Installation Methods

### Standard Installation
Install the stable version from PyPI:

```bash
pip install resemble-enhance --upgrade
```

For the latest pre-release version:

```bash
pip install resemble-enhance --upgrade --pre
```

Sources: [README.md:16-26]()

### Development Installation
For developers or those wanting the latest features:

```bash
git clone https://github.com/resemble-ai/resemble-enhance.git
cd resemble-enhance
pip install -e .
```

## Installation Architecture

### Installation and Package Structure

```mermaid
flowchart TD
    PipInstall["pip install resemble-enhance"] --> PyPI["PyPI Package Repository"]
    PyPI --> ResembleEnhancePackage["resemble_enhance Package"]
    
    ResembleEnhancePackage --> MainModule["__main__.py Module"]
    ResembleEnhancePackage --> EnhancerModule["enhancer Module"]
    ResembleEnhancePackage --> DenoiserModule["denoiser Module"]
    
    MainModule --> CommandLineEntry["Entry Point:\nresemble_enhance.enhancer.__main__:main"]
    
    CommandLineEntry --> ModelDownloader["Model Downloader\n(HuggingFace)"]
    
    ModelDownloader --> PretrainedModels["Pre-trained Models:\n- Denoiser\n- Enhancer"]
```

Sources: [setup.py:48-52](), [README.md:14-26]()

## Dependencies

Resemble Enhance automatically installs required Python packages during installation:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Audio Processing** | librosa | ≥0.10.1 | Audio analysis and feature extraction |
| | soundfile | ≥0.12.1 | Audio file I/O |
| | torchaudio | ≥2.1.1 | PyTorch audio utilities |
| | resampy | ≥0.4.2 | Audio resampling |
| **Machine Learning** | torch | ≥2.1.1 | PyTorch deep learning framework |
| | torchvision | ≥0.16.1 | PyTorch computer vision utilities |
| | deepspeed | ≥0.12.4 | Optimization library for training |
| **UI & Visualization** | matplotlib | ≥3.8.1 | Plotting and visualization |
| | gradio | ≥4.8.0 | Web interface for demos |
| **Core Utilities** | numpy | ≥1.26.2 | Numerical computing |
| | scipy | ≥1.11.4 | Scientific computing |
| | omegaconf | ≥2.3.0 | Configuration management |
| | tqdm | ≥4.66.1 | Progress bars |
| | tabulate | ≥0.8.10 | Tabular data formatting |

Sources: [requirements.txt:1-19](), [setup.py:44]()

### System Library Installation

#### Debian/Ubuntu:
```bash
sudo apt-get install libsox-dev
```

#### macOS:
```bash
brew install sox
```

#### Windows:
Install [Sox](https://sourceforge.net/projects/sox/files/sox/) and ensure it's in your PATH.

## Component Dependencies

### Component Dependency Graph

```mermaid
flowchart TD
    ResembleEnhance["resemble_enhance Package"] --> EnhancerComponent["enhancer Module"]
    ResembleEnhance --> DenoiserComponent["denoiser Module"]
    
    EnhancerComponent --> TorchDep["torch & torchaudio\n(Neural Networks)"]
    EnhancerComponent --> LibrosaDep["librosa\n(Audio Processing)"]
    EnhancerComponent --> NumpyDep["numpy\n(Numerical Computing)"]
    
    DenoiserComponent --> TorchDep
    DenoiserComponent --> LibrosaDep
    DenoiserComponent --> NumpyDep
    
    EnhancerComponent --> LCFM["LCFM\n(Latent Conditional Flow Matching)"]
    EnhancerComponent --> UnivNet["UnivNet Vocoder"]
    DenoiserComponent --> DenoiserModel["Denoiser Model"]
    
    WebInterface["Web Interface\n(app.py)"] --> GradioDep["gradio\n(Web UI Framework)"]
    WebInterface --> EnhancerComponent
    WebInterface --> DenoiserComponent
```

Sources: [requirements.txt:1-19](), [README.md:40-46]()

## Verifying Installation

After installation, verify that Resemble Enhance was installed correctly:

```bash
resemble-enhance --help
```

This should display the command-line interface help information.

## First Run and Model Download

When you first run Resemble Enhance, it automatically downloads required pre-trained models from HuggingFace. This requires an internet connection for the first run, and models are cached locally for future use.

### Initial Run Process

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "resemble-enhance CLI"
    participant Downloader as "ModelDownloader"
    participant HF as "HuggingFace Hub"
    participant Cache as "Local Cache"
    participant Pipeline as "Processing Pipeline"
    
    User->>CLI: resemble-enhance in_dir out_dir
    CLI->>Downloader: Check for models
    Downloader->>Cache: Check local cache
    
    alt Models not in cache
        Downloader->>HF: Request models
        HF->>Downloader: Download models
        Downloader->>Cache: Store models
    end
    
    Downloader->>CLI: Models ready
    CLI->>Pipeline: Process audio files
    Pipeline->>User: Enhanced audio in out_dir
```

Sources: [README.md:28-38]()

## Web Demo Setup

To run the web interface:

```bash
python app.py
```

This starts a local Gradio web server accessible in your browser.

Sources: [README.md:40-46]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Error**
   - Error: `SyntaxError` or message about incompatible Python version
   - Solution: Ensure Python 3.10+ is installed (`python --version`)

2. **Package Installation Failures**
   - Error: `ERROR: Could not build wheels for ...`
   - Solution: Install build tools (Linux: `build-essential`, Windows: Visual C++ Build Tools)

3. **Missing System Libraries**
   - Error: `ImportError: libsox.so.3: cannot open shared object file`
   - Solution: Install libsox-dev as shown in the System Library Installation section

4. **GPU Acceleration Issues**
   - Error: CUDA-related errors
   - Solution: Ensure compatible CUDA and cuDNN versions for your PyTorch version

## Next Steps

After installation, you can:

1. Learn how to use the command-line interface: [Command Line Interface](#5)
2. Understand the system architecture: [System Architecture](#3)
3. Run the web demo: [Web Demo](#7)
4. Train your own models: [Training](#6)

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/enhancer/download.py](resemble_enhance/enhancer/download.py)
- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)
- [resemble_enhance/enhancer/inference.py](resemble_enhance/enhancer/inference.py)

</details>



This page provides a comprehensive overview of the Resemble Enhance system architecture, explaining how its various components interact to provide speech denoising and enhancement capabilities. For installation instructions, see [Installation and Setup](#2). For details about the enhancer module specifically, see [Enhancer Module](#4).

## Core Components

Resemble Enhance consists of several interconnected components organized in a pipeline architecture. The system processes audio through two main stages: denoising and enhancement.

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(resemble-enhance)"]
        PythonAPI["Python API"]
        WebDemo["Web Demo\n(app.py)"]
    end
    
    subgraph "Core Processing Pipeline"
        Denoiser["Denoiser Module"]
        Enhancer["Enhancer Module"]
        
        subgraph "Enhancer Components"
            LCFM["Latent Conditional Flow Matching (LCFM)"]
            UnivNet["UnivNet Vocoder"]
            MelSpec["MelSpectrogram Converter"]
        end
    end
    
    subgraph "Model Management"
        ModelDownload["Model Downloader"]
        HuggingFace["HuggingFace Repository"]
    end
    
    Input["Input Audio"] --> CLI
    Input --> PythonAPI
    Input --> WebDemo
    
    CLI --> Denoiser
    PythonAPI --> Denoiser
    WebDemo --> Denoiser
    
    Denoiser --> Enhancer
    
    Enhancer --> LCFM
    Enhancer --> UnivNet
    Enhancer --> MelSpec
    
    CLI --> ModelDownload
    PythonAPI --> ModelDownload
    WebDemo --> ModelDownload
    
    ModelDownload <--> HuggingFace
    
    LCFM --> Output["Enhanced Audio"]
    UnivNet --> Output
```

Sources: [README.md:1-95](), [resemble_enhance/enhancer/download.py:1-30](), [resemble_enhance/enhancer/inference.py:1-42]()

## Enhancer Class Structure

The `Enhancer` class is the central component of the system, orchestrating the entire enhancement process. It integrates several specialized modules to process and improve audio quality.

```mermaid
classDiagram
    class Enhancer {
        +HParams hp
        +LCFM lcfm
        +MelSpectrogram mel_fn
        +UnivNet vocoder
        +Denoiser denoiser
        +Normalizer normalizer
        +forward(x, y, z)
        +to_mel(x)
        +configurate_(nfe, solver, lambd, tau)
    }
    
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +forward(x_mel, y_mel, ψ0)
    }
    
    class CFM {
        -Solver solver
        -SinusodialTimeEmbedding emb
        +sample(x, ψ0)
        +compute_losses(x, y, ψ0)
    }
    
    class UnivNet {
        +forward()
    }
    
    class MelSpectrogram {
        +forward()
    }
    
    class HParams {
        +cfm_solver_method
        +cfm_solver_nfe
        +lcfm_latent_dim
        +vocoder_extra_dim
        +denoiser_run_dir
    }
    
    Enhancer *-- LCFM
    Enhancer *-- UnivNet
    Enhancer *-- MelSpectrogram
    Enhancer *-- Denoiser
    Enhancer *-- Normalizer
    Enhancer *-- HParams
    
    LCFM *-- IRMAE
    LCFM *-- CFM
```

Sources: [resemble_enhance/enhancer/enhancer.py:20-198]()

The `Enhancer` class takes a `HParams` object for configuration and contains the following key components:

1. **LCFM (Latent Conditional Flow Matching)**: Core enhancement algorithm that transforms noisy mel-spectrograms
2. **MelSpectrogram**: Converts audio waveforms to mel-spectrograms for processing
3. **UnivNet**: Vocoder that converts processed mel-spectrograms back to audio waveforms
4. **Denoiser**: Module for removing noise from input audio
5. **Normalizer**: Normalizes data for consistent processing

## Data Flow During Inference

During the inference process, audio moves through the system in a specific sequence of transformations. The following diagram illustrates this flow from input to output.

```mermaid
flowchart TD
    Input["Input Audio"] --> |"Load Audio"| AudioWaveform["Audio Waveform (wav)"]
    
    subgraph "Optional Denoising"
        AudioWaveform --> |"If denoise_only=True"| Denoiser["Denoiser"]
        Denoiser --> DenoisedAudio["Denoised Audio"]
    end
    
    AudioWaveform --> |"If enhance"| MelConverter["Convert to Mel-Spectrogram"]
    DenoisedAudio --> |"If enhance"| MelConverter
    
    MelConverter --> NormalizedMel["Normalized Mel-Spectrogram"]
    
    subgraph "Enhancement Process"
        NormalizedMel --> |"LCFM with CFM"| LCFM["Latent Conditional Flow Matching"]
        LCFM --> |"Apply Solver"| ProcessedMel["Processed Mel-Spectrogram"]
        ProcessedMel --> Vocoder["UnivNet Vocoder"]
    end
    
    Vocoder --> EnhancedAudio["Enhanced Audio"]
    DenoisedAudio --> |"If denoise_only=True"| Output["Output Audio"]
    EnhancedAudio --> |"If enhance"| Output
    
    subgraph "Config Parameters"
        Parameters["Parameters:\n- nfe (Number of Function Evaluations)\n- solver (midpoint, rk4, euler)\n- lambd (Denoiser Strength)\n- tau (CFM Prior Temperature)"]
    end
    
    Parameters -.-> LCFM
```

Sources: [resemble_enhance/enhancer/inference.py:14-41](), [resemble_enhance/enhancer/enhancer.py:134-193]()

## Model Management System

Resemble Enhance uses pre-trained models stored in the HuggingFace repository. These models are automatically downloaded when needed.

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI/API"
    participant Loader as "load_enhancer()"
    participant Downloader as "download()"
    participant HF as "HuggingFace"
    participant LocalCache as "Local Model Cache"
    
    User->>CLI: Request enhancement
    CLI->>Loader: load_enhancer()
    
    Loader->>LocalCache: Check if model exists
    
    alt Model not in cache
        Loader->>Downloader: download()
        Downloader->>HF: Request model files
        HF-->>Downloader: Send model files
        Downloader->>LocalCache: Save files
    end
    
    LocalCache-->>Loader: Return model path
    Loader-->>CLI: Return loaded enhancer
    CLI-->>User: Process audio
```

Sources: [resemble_enhance/enhancer/download.py:10-30](), [resemble_enhance/enhancer/inference.py:14-25]()

The download process retrieves several key files:
- `hparams.yaml`: Configuration parameters
- `ds/G/latest`: Latest model checkpoint reference
- `ds/G/default/mp_rank_00_model_states.pt`: Model weights

## Configuration System

The system is highly configurable through HParams objects, which control both training and inference behavior. Key configuration parameters include:

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| nfe | Number of Function Evaluations | 1-128 | 32 |
| solver | Solver method | midpoint, rk4, euler | midpoint |
| lambd | Denoiser strength | 0-1 | 0.5 |
| tau | CFM prior temperature | 0-1 | 0.5 |
| lcfm_latent_dim | Latent dimension size | - | - |
| lcfm_training_mode | Training mode | "cfm" or other | - |
| vocoder_extra_dim | Extra dimension for vocoder | - | - |

Sources: [resemble_enhance/enhancer/enhancer.py:35-76](), [resemble_enhance/enhancer/inference.py:33-41]()

## Training Pipeline Architecture

The training process consists of multiple stages that need to be executed in sequence. This architecture allows for progressive training of the system components.

```mermaid
flowchart TD
    subgraph "Data Preparation"
        FG["Foreground Speech Dataset (fg)"]
        BG["Background Non-Speech Dataset (bg)"]
        RIR["Room Impulse Response Dataset (rir)"]
    end
    
    subgraph "Training Process"
        DenoiserTrain["Denoiser Training\n(Optional Warmup)"]
        EnhancerStage1["Enhancer Stage 1\n(Autoencoder & Vocoder)"]
        EnhancerStage2["Enhancer Stage 2\n(Latent CFM)"]
    end
    
    subgraph "Configuration Files"
        DenoiserConfig["denoiser.yaml"]
        EnhancerStage1Config["enhancer_stage1.yaml"]
        EnhancerStage2Config["enhancer_stage2.yaml"]
    end
    
    FG --> DenoiserTrain
    BG --> DenoiserTrain
    RIR --> DenoiserTrain
    
    DenoiserConfig --> DenoiserTrain
    DenoiserTrain --> |"Pre-trained Denoiser"| EnhancerStage1
    
    FG --> EnhancerStage1
    BG --> EnhancerStage1
    RIR --> EnhancerStage1
    
    EnhancerStage1Config --> EnhancerStage1
    EnhancerStage1 --> |"Pre-trained Autoencoder & Vocoder"| EnhancerStage2
    
    FG --> EnhancerStage2
    BG --> EnhancerStage2
    RIR --> EnhancerStage2
    
    DenoiserTrain --> |"Pre-trained Denoiser"| EnhancerStage2
    
    EnhancerStage2Config --> EnhancerStage2
    
    DenoiserTrain --> |"Saves to"| DenoiserModel["runs/denoiser"]
    EnhancerStage1 --> |"Saves to"| EnhancerStage1Model["runs/enhancer_stage1"]
    EnhancerStage2 --> |"Saves to"| EnhancerStage2Model["runs/enhancer_stage2"]
```

Sources: [README.md:48-91]()

The training process is divided into three main stages:

1. **Denoiser Warmup** (recommended but optional):
   - Trains the denoiser module independently
   - Configured via `denoiser.yaml`
   - Output saved to `runs/denoiser`

2. **Enhancer Stage 1**:
   - Trains the autoencoder and vocoder components
   - Configured via `enhancer_stage1.yaml`
   - Output saved to `runs/enhancer_stage1`

3. **Enhancer Stage 2**:
   - Trains the latent conditional flow matching (CFM) model
   - Uses pre-trained components from previous stages
   - Configured via `enhancer_stage2.yaml`
   - Output saved to `runs/enhancer_stage2`

Each stage requires datasets for foreground speech, background non-speech, and room impulse responses (RIR).

## Interfaces

Resemble Enhance provides three primary interfaces for users:

```mermaid
graph LR
    subgraph "User Interfaces"
        CLI["Command Line Interface\n(resemble-enhance)"]
        API["Python API\n(import resemble_enhance)"]
        Web["Web Demo\n(app.py)"]
    end
    
    subgraph "Core Functions"
        denoise["denoise()\nresemble_enhance.enhancer.inference"]
        enhance["enhance()\nresemble_enhance.enhancer.inference"]
    end
    
    CLI --> denoise
    CLI --> enhance
    API --> denoise
    API --> enhance
    Web --> denoise
    Web --> enhance
```

Sources: [README.md:12-46](), [resemble_enhance/enhancer/inference.py:27-41]()

1. **Command Line Interface**:
   - Simple command: `resemble-enhance in_dir out_dir`
   - Optional `--denoise_only` flag for denoising without enhancement

2. **Python API**:
   - Provides direct access to the `denoise()` and `enhance()` functions
   - Allows fine-tuning of enhancement parameters

3. **Web Demo**:
   - Built with Gradio
   - Available as a HuggingFace Space
   - Can be run locally: `python app.py`

## Summary

The Resemble Enhance system employs a sophisticated architecture that combines denoising and enhancement components to improve speech audio quality. The system is designed with modularity in mind, allowing components to be trained and deployed independently. The core of the system is the Enhancer module, which uses Latent Conditional Flow Matching (LCFM) along with a vocoder to transform noisy or low-quality audio into enhanced, high-quality output.

For more detailed information on the Denoiser and Enhancer pipeline, see [Denoiser and Enhancer Pipeline](#3.1). For information about the data flow during the enhancement process, see [Data Flow](#3.2).

Sources: [README.md:1-95](), [resemble_enhance/enhancer/enhancer.py:20-198](), [resemble_enhance/enhancer/inference.py:1-41](), [resemble_enhance/enhancer/download.py:1-30]()

---

# Page: Denoiser and Enhancer Pipeline

# Denoiser and Enhancer Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config/denoiser.yaml](config/denoiser.yaml)
- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)

</details>



This page details the two-stage pipeline at the core of Resemble Enhance, consisting of the denoiser and enhancer modules. We'll explore the architecture of this pipeline, how these components interact, and the data flow between them. For detailed information about the Enhancer Module specifically, see [Enhancer Module](#4).

## Overview

Resemble Enhance employs a two-stage approach to audio enhancement:

1. **Denoiser Module**: Separates speech from background noise
2. **Enhancer Module**: Improves perceptual quality by restoring audio distortions and extending bandwidth

Together, these modules form a comprehensive pipeline that transforms low-quality, noisy audio into clean, high-quality speech.

Sources: [README.md:10-10]()

## Pipeline Architecture

Here's a high-level architectural view of how the denoiser and enhancer modules are integrated within the Resemble Enhance system:

```mermaid
flowchart TD
    subgraph "resemble-enhance" 
        Input["Input Audio"] --> Denoiser
        
        subgraph "Two-Stage Processing Pipeline"
            Denoiser["Denoiser Module"] --> |"Clean Speech"| Enhancer["Enhancer Module"]
            
            subgraph "Enhancer Components"
                Enhancer --> MelConverter["MelSpectrogram"]
                MelConverter --> Normalizer["Normalizer"]
                Normalizer --> LCFM["Latent Conditional Flow Matching"]
                LCFM --> Vocoder["UnivNet Vocoder"]
            end
        end
        
        Denoiser -->|"Denoise Only Mode"| Output["Output Audio"]
        Vocoder --> Output
    end
```

Sources: [README.md:10-10](), [resemble_enhance/enhancer/enhancer.py:34-109]()

## Denoiser Module

The denoiser module is responsible for separating speech from background noise. It can be used independently (with the `--denoise_only` flag) or as the first stage in the full enhancement pipeline.

### Key Characteristics

- Removes background noise while preserving speech
- Acts as an optional preprocessing step for the enhancer
- Can be trained separately through a warmup process

The denoiser is loaded from a pre-trained model specified in the configuration during enhancer initialization.

Sources: [README.md:34-38](), [resemble_enhance/enhancer/enhancer.py:63-63](), [resemble_enhance/enhancer/enhancer.py:128-131]()

## Enhancer Module

The enhancer is the primary component responsible for audio quality improvement. It builds upon the output of the denoiser and performs additional processing to enhance perceptual quality.

### Components of the Enhancer

```mermaid
classDiagram
    class Enhancer {
        +HParams hp
        +LCFM lcfm
        +MelSpectrogram mel_fn
        +UnivNet vocoder
        +Denoiser denoiser
        +Normalizer normalizer
        +forward(x, y, z)
        +to_mel(x)
        +configurate_(nfe, solver, lambd, tau)
    }
    
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +forward(x_mel, y_mel, ψ0)
    }
    
    class CFM {
        -Solver solver
        -cond_dim
        -output_dim
        +sample(x, ψ0)
    }
    
    class MelSpectrogram {
        +forward()
    }
    
    class UnivNet {
        +forward()
    }
    
    class Normalizer {
        +forward()
    }
    
    Enhancer *-- LCFM : contains
    Enhancer *-- MelSpectrogram : contains
    Enhancer *-- UnivNet : contains
    Enhancer *-- Denoiser : contains
    Enhancer *-- Normalizer : contains
    LCFM *-- CFM : contains
```

Sources: [resemble_enhance/enhancer/enhancer.py:34-109]()

## Data Flow Through the Pipeline

The following diagram illustrates how audio flows through the denoiser and enhancer pipeline during inference:

```mermaid
flowchart TD
    Input["Input Audio (wav)"] --> |"Load & Normalize"| NormalizedAudio["Normalized Waveform"]
    
    subgraph "Processing Pipeline"
        NormalizedAudio --> |"Optional"| Denoiser["Denoiser.forward()"]
        Denoiser --> DenoisedAudio["Denoised Audio"]
        
        NormalizedAudio --> |"If denoise_only=False"| MelConverter["Enhancer.to_mel()"]
        DenoisedAudio --> |"If denoise_only=False"| MelConverter
        
        MelConverter --> OriginalMel["Original Mel-Spectrogram"]
        
        subgraph "Enhancement Process"
            OriginalMel --> Normalizer["Normalizer"]
            Normalizer --> NormalizedMel["Normalized Mel-Spectrogram"]
            
            NormalizedMel --> |"x_mel_denoised"| LCFM["LCFM.forward()"]
            NormalizedMel --> |"ψ0 (prior)"| LCFM
            
            LCFM --> EnhancedMel["Enhanced Mel-Spectrogram"]
            EnhancedMel --> Vocoder["UnivNet.forward()"]
            Vocoder --> EnhancedAudio["Enhanced Audio Waveform"]
        end
    end
    
    DenoisedAudio --> |"If denoise_only=True"| Output["Output Audio"]
    EnhancedAudio --> |"If denoise_only=False"| Output
```

Sources: [resemble_enhance/enhancer/enhancer.py:145-198]()

## Pipeline Execution Flow

The core of the pipeline's execution is in the `forward` method of the Enhancer class:

1. **Input Normalization**: The input audio waveform is normalized to have a peak amplitude of 1.0
2. **Mel Conversion**: The normalized audio is converted to mel-spectrograms
3. **Denoising (Optional)**: If in training mode or if lambda > 0, the audio is denoised
4. **Enhancement**: The mel-spectrograms are processed through LCFM to produce enhanced spectrograms
5. **Vocoder**: The enhanced mel-spectrograms are converted back to audio waveforms

The pipeline allows flexibility through a "denoise_only" mode, which bypasses the enhancement steps.

Sources: [resemble_enhance/enhancer/enhancer.py:145-198]()

## Configurable Parameters

The pipeline can be fine-tuned using several parameters that control both the denoising and enhancement processes:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| `nfe` | Number of Function Evaluations | Controls the solver accuracy in LCFM (higher is more accurate but slower) |
| `solver` | Solver Method | Determines the ODE solver algorithm (e.g., euler, midpoint, rk4) |
| `lambd` | Denoiser Strength | Controls the balance between original and denoised audio (0-1) |
| `tau` | Prior Temperature | Controls the influence of the prior in LCFM (0-1) |

These parameters can be set using the `configurate_` method in the Enhancer class.

Sources: [resemble_enhance/enhancer/enhancer.py:133-143]()

## Training the Pipeline

The pipeline components can be trained separately or together:

1. **Denoiser Warmup (Optional)**: 
   ```bash
   python -m resemble_enhance.denoiser.train --yaml config/denoiser.yaml runs/denoiser
   ```

2. **Enhancer Stage 1** (Autoencoder & Vocoder training):
   ```bash
   python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage1.yaml runs/enhancer_stage1
   ```

3. **Enhancer Stage 2** (Latent CFM training):
   ```bash
   python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage2.yaml runs/enhancer_stage2
   ```

Sources: [README.md:70-91]()

## Implementation Details

The pipeline implementation establishes a clear separation of concerns while maintaining efficient data flow between components. The `Enhancer` class serves as the orchestrator, managing the interaction between the denoiser and the enhancement components (LCFM, Normalizer, UnivNet).

Notably, the pipeline implements a configurable mixing strategy between the original and denoised audio using the `lambd` parameter, allowing users to control the strength of the denoising effect. During training, this parameter is sampled from a Beta distribution to encourage robustness.

Sources: [resemble_enhance/enhancer/enhancer.py:34-198]()

---

# Page: Data Flow

# Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/__main__.py](resemble_enhance/enhancer/__main__.py)
- [resemble_enhance/enhancer/download.py](resemble_enhance/enhancer/download.py)
- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)
- [resemble_enhance/enhancer/inference.py](resemble_enhance/enhancer/inference.py)

</details>



This page explains the complete data flow during inference in the Resemble Enhance system, from raw input audio to enhanced output. For details about the architectural components themselves, see [System Architecture](#3) and [Denoiser and Enhancer Pipeline](#3.1).

## Overview of Inference Flow

The Resemble Enhance system processes audio through a configurable pipeline that can perform either denoising only or full enhancement with denoising. The diagram below illustrates the high-level data flow during inference:

```mermaid
flowchart TD
    subgraph "Input"
        input["Input Audio (.wav)"]
        device["Device Selection\n(CPU or CUDA)"]
        config["Configuration Parameters\n- nfe: Number of Function Evaluations\n- solver: Numerical solver type\n- lambd: Denoiser strength\n- tau: CFM prior temperature"]
    end

    subgraph "Processing Pipeline"
        loadAudio["Load Audio\nand Normalize"]
        denoiseCheck{"denoise_only?"}
        
        subgraph "Denoising Path"
            denoiser["Denoiser"]
        end
        
        subgraph "Enhancement Path"
            melConversion["Convert to\nMel-Spectrogram"]
            normalize["Normalize\nMel-Spectrogram"]
            applyDenoising["Apply Denoising\n(strength controlled by lambd)"]
            lcfm["Latent Conditional\nFlow Matching (LCFM)"]
            vocoder["UnivNet Vocoder"]
        end
    end

    subgraph "Output"
        outputAudio["Enhanced Audio (.wav)"]
    end

    input --> loadAudio
    device --> loadAudio
    loadAudio --> denoiseCheck
    
    denoiseCheck -->|"Yes"| denoiser
    denoiseCheck -->|"No"| melConversion
    
    melConversion --> normalize
    normalize --> applyDenoising
    config --> applyDenoising
    config --> lcfm
    
    applyDenoising --> lcfm
    lcfm --> vocoder
    vocoder --> outputAudio
    
    denoiser --> outputAudio
```

Sources: [resemble_enhance/enhancer/__main__.py:95-121](), [resemble_enhance/enhancer/inference.py:27-41]()

## Detailed Data Flow

### Input Processing

The inference process begins with loading an audio file and normalizing it. The audio is converted to mono if it has multiple channels.

```mermaid
flowchart LR
    audioFile["Audio File\n(.wav)"] --> loadAudio["torchaudio.load()"]
    loadAudio --> monoConversion["Convert to Mono\ndwav.mean(0)"]
    monoConversion --> normalization["Normalize\n(_normalize_wav)"]
```

Sources: [resemble_enhance/enhancer/__main__.py:100-101](), [resemble_enhance/enhancer/enhancer.py:160-162]()

### Denoising-Only Path

When the `denoise_only` flag is set, the audio bypasses the enhancement pipeline and is processed solely by the denoiser model.

```mermaid
flowchart LR
    normalizedAudio["Normalized Audio"] --> loadDenoiser["load_denoiser()\nfrom denoiser_run_dir"]
    loadDenoiser --> denoise["denoiser(dwav, sr)"]
    denoise --> outputAudio["Denoised Audio"]
```

Sources: [resemble_enhance/enhancer/inference.py:28-30]()

### Enhancement Path

The full enhancement process is more complex and involves multiple steps:

1. **Model Loading**: First, the enhancer model is loaded, downloading pre-trained weights if necessary
2. **Configuration**: Parameters for the numerical solver and denoising strength are set
3. **Processing**: The audio is processed through the full pipeline

```mermaid
flowchart TD
    subgraph "Model Loading"
        checkModel{"Model\nAvailable?"}
        downloadModel["download()\nFrom HuggingFace"]
        loadHP["Load HParams\nfrom run_dir"]
        createEnhancer["Create Enhancer\nInstance"]
        loadStateDict["Load State Dict\nfrom mp_rank_00_model_states.pt"]
    end

    subgraph "Configuration"
        configSolver["Configure Solver\nnfe, solver method"]
        configTau["Set tau\n(prior temperature)"]
        configLambd["Set lambd\n(denoiser strength)"]
    end

    subgraph "Audio Processing"
        melConversion["to_mel()\nConvert to Mel-Spectrogram"]
        normalize["normalizer()\nNormalize Mel-Spectrogram"]
        denoising["_may_denoise()\nOptional Denoising"]
        lcfmProcess["lcfm()\nProcess with LCFM"]
        vocoderGen["vocoder()\nGenerate Audio"]
    end

    checkModel -->|"No"| downloadModel
    downloadModel --> loadHP
    checkModel -->|"Yes"| loadHP
    loadHP --> createEnhancer
    createEnhancer --> loadStateDict
    
    loadStateDict --> configSolver
    configSolver --> configTau
    configTau --> configLambd
    
    configLambd --> melConversion
    melConversion --> normalize
    normalize --> denoising
    denoising --> lcfmProcess
    lcfmProcess --> vocoderGen
    vocoderGen --> outputAudio["Enhanced Audio"]
```

Sources: [resemble_enhance/enhancer/inference.py:15-41](), [resemble_enhance/enhancer/enhancer.py:134-197]()

## Key Data Transformation Steps

The enhancement process involves several key data transformation steps:

### 1. Audio to Mel-Spectrogram Conversion

Raw audio waveforms are converted to mel-spectrograms which serve as a more tractable representation for the enhancement models.

```mermaid
flowchart LR
    audio["Audio Waveform\n(b t)"] --> melFn["mel_fn\n(MelSpectrogram)"]
    melFn --> melSpec["Mel-Spectrogram\n(b d t)"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:98-107]()

### 2. Normalization

Mel-spectrograms are normalized to ensure consistent processing regardless of input volume.

```mermaid
flowchart LR
    melSpec["Mel-Spectrogram\n(b d t)"] --> normalizer["normalizer\n(Normalizer)"]
    normalizer --> normalizedMel["Normalized Mel-Spectrogram\n(b d t)"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:164-166]()

### 3. Denoising (Optional)

If denoising is enabled, the audio is processed through the denoiser model with a strength controlled by the `lambd` parameter. This parameter blends the original and denoised mel-spectrograms:

```mermaid
flowchart TD
    originalMel["Original Mel\n(x_mel_original)"] --> denoiser["denoiser()"]
    denoiser --> denoisedMel["Denoised Mel\n(x_mel_denoised)"]
    
    denoisedMel --> blend["Blend\nλ * denoised + (1-λ) * original"]
    originalMel --> blend
    lambda["lambd Parameter\n(0.0 to 1.0)"] --> blend
    
    blend --> finalMel["Final Mel for Enhancement"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:174-181]()

### 4. Latent Conditional Flow Matching (LCFM)

The normalized and potentially denoised mel-spectrogram is processed through the LCFM module, which applies flow-based enhancement:

```mermaid
flowchart LR
    inputMel["Input Mel\n(x_mel_denoised)"] --> lcfm["lcfm()\nLCFM Processing"]
    
    subgraph "LCFM Internal Flow"
        irmae["IRMAE\n(Autoencoder)"]
        cfm["CFM\n(Conditional Flow Matching)"]
        solver["Solver\n(euler/midpoint/rk4)"]
    end
    
    lcfm --> lcfmDecoded["LCFM Decoded Mel\n(lcfm_decoded)"]
    
    nfe["nfe Parameter\n(Number of Function Evaluations)"] --> solver
    solverType["solver Parameter\n(midpoint/rk4/euler)"] --> solver
    tau["tau Parameter\n(Prior Temperature)"] --> cfm
```

Sources: [resemble_enhance/enhancer/enhancer.py:188-191]()

### 5. Vocoder Synthesis

Finally, the processed mel-spectrogram is converted back to audio using the UnivNet vocoder:

```mermaid
flowchart LR
    lcfmDecoded["LCFM Decoded Mel\n(lcfm_decoded)"] --> vocoder["vocoder()\nUnivNet Vocoder"]
    vocoder --> outputAudio["Enhanced Audio\n(o)"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:193-196]()

## Configuration Parameters

The inference process can be controlled through several key parameters:

| Parameter | Description | Default | Valid Range | Effect |
|-----------|-------------|---------|------------|--------|
| `nfe` | Number of Function Evaluations | 64 | 1-128 | Controls the precision of the numerical solver. Higher values give better results but slower processing. |
| `solver` | Numerical solver method | "midpoint" | "midpoint", "rk4", "euler" | Determines the ODE solver algorithm. "midpoint" balances quality and speed. |
| `lambd` | Denoiser strength | 1.0 | 0.0-1.0 | Controls how much denoising is applied. 0.0 = no denoising, 1.0 = full denoising. |
| `tau` | CFM prior temperature | 0.5 | 0.0-1.0 | Controls the prior temperature in the Conditional Flow Matching model. |

Sources: [resemble_enhance/enhancer/__main__.py:42-65](), [resemble_enhance/enhancer/enhancer.py:134-143]()

## System Components and Data Flow Implementation

The following code entities are responsible for handling the data flow during inference:

1. **Entry Points:**
   - `enhance()` function in [resemble_enhance/enhancer/inference.py:34-41]()
   - `denoise()` function in [resemble_enhance/enhancer/inference.py:28-30]()

2. **Model Loading:**
   - `load_enhancer()` function in [resemble_enhance/enhancer/inference.py:15-24]()
   - `download()` function in [resemble_enhance/enhancer/download.py:21-30]()

3. **Processing Pipeline:**
   - `Enhancer.forward()` method in [resemble_enhance/enhancer/enhancer.py:145-198]()
   - `Enhancer.to_mel()` method in [resemble_enhance/enhancer/enhancer.py:98-107]()
   - `Enhancer.configurate_()` method in [resemble_enhance/enhancer/enhancer.py:134-143]()

The main data flow is orchestrated by the `Enhancer` class, which contains all necessary components (denoiser, LCFM, vocoder) and coordinates the transformation of input audio through various processing stages to produce the enhanced output.

## Summary

The data flow in Resemble Enhance follows a logical progression from raw audio through various transformation stages to produce enhanced audio. The system offers flexibility through configuration parameters that allow fine-tuning the enhancement process according to specific needs. The inference pipeline can be simplified to just denoising or expanded to full enhancement depending on the desired outcome.

---

# Page: Enhancer Module

# Enhancer Module

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/download.py](resemble_enhance/enhancer/download.py)
- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)
- [resemble_enhance/enhancer/inference.py](resemble_enhance/enhancer/inference.py)

</details>



The Enhancer Module is the core component of the Resemble Enhance system responsible for improving the quality of audio signals beyond basic noise reduction. It leverages advanced generative models to transform low-quality audio into high-fidelity speech. This page provides a technical explanation of the enhancer's architecture, components, and usage.

For information about the overall system architecture and how the enhancer fits within the pipeline, see [System Architecture](#3). For details about the denoiser component that often precedes enhancement, see [Denoiser and Enhancer Pipeline](#3.1).

## Core Components and Architecture

The Enhancer Module consists of several integrated components that work together to transform degraded audio into enhanced output.

```mermaid
classDiagram
    class Enhancer {
        +HParams hp
        +LCFM lcfm
        +MelSpectrogram mel_fn
        +UnivNet vocoder
        +Denoiser denoiser
        +Normalizer normalizer
        +forward(x, y, z)
        +to_mel(x)
        +configurate_(nfe, solver, lambd, tau)
        +_may_denoise(x, y)
    }
    
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +forward(x_mel, y_mel, ψ0)
        +eval_tau_(tau)
    }
    
    class CFM {
        -Solver solver
        -SinusodialTimeEmbedding emb
        -cond_dim
        -output_dim
        +sample(x, ψ0)
        +compute_losses(x, y, ψ0)
    }
    
    class UnivNet {
        +forward()
    }
    
    class MelSpectrogram {
        +forward()
    }
    
    class Normalizer {
        +forward()
        +eval()
    }
    
    Enhancer *-- LCFM : "uses"
    Enhancer *-- UnivNet : "uses for vocoding"
    Enhancer *-- MelSpectrogram : "uses for feature extraction"
    Enhancer *-- Normalizer : "uses for normalization"
    LCFM *-- CFM : "contains"
    LCFM *-- IRMAE : "contains"
```

Sources: [resemble_enhance/enhancer/enhancer.py:34-198]()

### Key Components

1. **Latent Conditional Flow Matching (LCFM)**: The core algorithm that performs the enhancement by modeling the probability flow between noisy and clean representations in a latent space.

2. **UnivNet Vocoder**: Converts processed mel-spectrograms back into waveforms, providing the final enhanced audio output.

3. **MelSpectrogram Converter**: Transforms audio waveforms into mel-spectrograms for processing by the LCFM.

4. **Normalizer**: Provides normalization of mel-spectrograms to ensure consistent processing.

5. **Denoiser** (optional): Can be used as a preprocessing step to reduce noise before enhancement.

Sources: [resemble_enhance/enhancer/enhancer.py:41-64]()

## Data Flow During Enhancement

The following diagram illustrates how audio data flows through the Enhancer Module during inference:

```mermaid
flowchart TD
    InputAudio["Input Audio\n(x: Tensor)"] --> |"_normalize_wav()"| NormalizedAudio["Normalized Audio\n(b t)"]
    
    NormalizedAudio --> |"to_mel()"| OriginalMel["Original Mel-Spectrogram\n(x_mel_original)"]
    OriginalMel --> |"normalizer()"| NormalizedOriginalMel["Normalized Mel-Spectrogram"]
    
    subgraph "Optional Denoising"
        NormalizedAudio --> |"If lambd > 0"| DenoiseFn["_may_denoise()"]
        DenoiseFn --> DenoisedAudio["Denoised Audio"]
        DenoisedAudio --> |"to_mel()"| DenoisedMel["Denoised Mel-Spectrogram"]
        DenoisedMel --> |"normalizer()"| NormalizedDenoisedMel["Normalized Denoised Mel"]
    end
    
    NormalizedOriginalMel --> |"If lambd = 0"| MelInput["Mel Input to LCFM"]
    NormalizedDenoisedMel --> |"If lambd > 0\n(weighted blend)"| MelInput
    
    subgraph "LCFM Processing"
        MelInput --> LCFM["lcfm.forward()\nLatent Conditional Flow Matching"]
        LCFM --> EnhancedMel["Enhanced Mel-Spectrogram\n(lcfm_decoded)"]
    end
    
    EnhancedMel --> Vocoder["vocoder.forward()\nUnivNet Vocoder"]
    Vocoder --> OutputAudio["Enhanced Audio Output\n(o: Tensor)"]
```

Sources: [resemble_enhance/enhancer/enhancer.py:145-198](), [resemble_enhance/enhancer/inference.py:33-41]()

## Initialization and Configuration

The Enhancer is initialized with a set of hyperparameters that control its behavior. These hyperparameters include the dimensions of the mel-spectrogram, latent space dimensions, and solver settings for the LCFM.

```mermaid
flowchart TD
    LoadEnhancer["load_enhancer()"] --> |"1. Download models if needed"| Download["download()"]
    Download --> |"Returns run_dir"| LoadHP["HParams.load(run_dir)"]
    LoadHP --> |"hp"| CreateEnhancer["Enhancer(hp)"]
    CreateEnhancer --> |"2. Initialize components"| InitComponents["Initialize LCFM, UnivNet, etc."]
    CreateEnhancer --> |"3. Load pre-trained weights"| LoadWeights["Load state_dict"]
    LoadWeights --> |"4. Move to device"| ToDevice["enhancer.to(device)"]
    ToDevice --> |"Returns configured enhancer"| ConfigurateEnhancer["enhancer.configurate_()"]
    ConfigurateEnhancer --> |"Set nfe, solver, lambd, tau"| ReadyEnhancer["Ready for inference"]
```

Sources: [resemble_enhance/enhancer/inference.py:14-24](), [resemble_enhance/enhancer/enhancer.py:35-77](), [resemble_enhance/enhancer/enhancer.py:133-144]()

## Configuration Parameters

The Enhancer's behavior can be fine-tuned using several parameters:

| Parameter | Type | Range | Description |
|-----------|------|-------|-------------|
| `nfe` | int | (0, 128] | Number of Function Evaluations - controls the number of steps in the solver, affecting quality/speed tradeoff |
| `solver` | string | "midpoint", "rk4", "euler" | Numerical solver method for the flow equations |
| `lambd` | float | [0, 1] | Denoiser strength - controls how much denoising is applied before enhancement |
| `tau` | float | [0, 1] | Prior temperature - controls the sampling temperature for the LCFM |

These parameters are set using the `configurate_` method and are validated during the enhancement process:

```python
def configurate_(self, nfe, solver, lambd, tau):
    """
    Args:
        nfe: number of function evaluations
        solver: solver method
        lambd: denoiser strength [0, 1]
        tau: prior temperature [0, 1]
    """
    self.lcfm.cfm.solver.configurate_(nfe, solver)
    self.lcfm.eval_tau_(tau)
    self._eval_lambd = lambd
```

Sources: [resemble_enhance/enhancer/enhancer.py:133-144](), [resemble_enhance/enhancer/inference.py:34-38]()

## Forward Pass - Enhancement Process

The enhancement process involves several steps:

1. **Normalization**: The input audio is normalized to have a peak amplitude of 1.0.
2. **Mel-Spectrogram Conversion**: The normalized audio is converted to a mel-spectrogram.
3. **Optional Denoising**: If `lambd > 0`, denoising is applied, and the result is blended with the original.
4. **LCFM Processing**: The (potentially denoised) mel-spectrogram is processed by the LCFM.
5. **Vocoding**: The processed mel-spectrogram is converted back to an audio waveform.

This process is implemented in the `forward` method of the `Enhancer` class:

```python
def forward(self, x: Tensor, y: Tensor | None = None, z: Tensor | None = None):
    """
    Args:
        x: (b t), mix wavs (fg + bg)
        y: (b t), fg clean wavs
        z: (b t), fg distorted wavs
    Returns:
        o: (b t), reconstructed wavs
    """
    # [Implementation details...]
```

Sources: [resemble_enhance/enhancer/enhancer.py:145-198]()

## Model Loading and Inference

The Enhancer uses pre-trained models stored on HuggingFace. These are automatically downloaded when needed through the `download` function:

```mermaid
flowchart TD
    EnhanceFunction["enhance()"] --> |"Validate parameters"| ValidateParams["Validate nfe, solver, lambd, tau"]
    ValidateParams --> |"Load model"| LoadEnhancer["load_enhancer(run_dir, device)"]
    LoadEnhancer --> |"If model not cached"| DownloadModel["download()"]
    DownloadModel --> |"Download from HuggingFace"| HuggingFace["huggingface.co/ResembleAI/resemble-enhance"]
    LoadEnhancer --> |"Configure enhancer"| ConfigurateEnhancer["enhancer.configurate_()"]
    ConfigurateEnhancer --> |"Run inference"| InferenceFunction["inference()"]
    InferenceFunction --> |"Return enhanced audio"| EnhancedAudio["Enhanced Audio"]
```

Sources: [resemble_enhance/enhancer/inference.py:14-41](), [resemble_enhance/enhancer/download.py:10-30]()

The `download` function retrieves necessary model files:

```python
def download(run_dir: str | Path | None = None):
    relpaths = ["hparams.yaml", "ds/G/latest", "ds/G/default/mp_rank_00_model_states.pt"]
    for relpath in relpaths:
        path = get_target_path(relpath, run_dir=run_dir)
        if path.exists():
            continue
        url = get_source_url(relpath)
        path.parent.mkdir(parents=True, exist_ok=True)
        torch.hub.download_url_to_file(url, str(path))
    return get_target_path("", run_dir=run_dir)
```

Sources: [resemble_enhance/enhancer/download.py:21-30]()

## Usage Examples

The Enhancer Module is typically used through the `enhance` function, which provides a simple interface for audio enhancement:

```python
@torch.inference_mode()
def enhance(dwav, sr, device, nfe=32, solver="midpoint", lambd=0.5, tau=0.5, run_dir=None):
    assert 0 < nfe <= 128, f"nfe must be in (0, 128], got {nfe}"
    assert solver in ("midpoint", "rk4", "euler"), f"solver must be in ('midpoint', 'rk4', 'euler'), got {solver}"
    assert 0 <= lambd <= 1, f"lambd must be in [0, 1], got {lambd}"
    assert 0 <= tau <= 1, f"tau must be in [0, 1], got {tau}"
    enhancer = load_enhancer(run_dir, device)
    enhancer.configurate_(nfe=nfe, solver=solver, lambd=lambd, tau=tau)
    return inference(model=enhancer, dwav=dwav, sr=sr, device=device)
```

Sources: [resemble_enhance/enhancer/inference.py:33-41]()

For more information about using the Enhancer through the command-line interface, see [Command Line Interface](#5).

## Summary

The Enhancer Module is a sophisticated audio enhancement system that uses Latent Conditional Flow Matching to transform degraded audio into high-quality output. It processes audio through a series of steps including normalization, mel-spectrogram conversion, LCFM processing, and vocoding. The system is highly configurable, allowing fine-tuning of the enhancement process through several parameters. Pre-trained models are automatically downloaded from HuggingFace, making the system easy to use without requiring manual model management.

The Enhancer represents a significant advance in audio enhancement technology, capable of producing high-quality speech from degraded inputs. For more details on how this system is trained, see [Training](#6).

---

# Page: Latent Conditional Flow Matching

# Latent Conditional Flow Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/enhancer.py](resemble_enhance/enhancer/enhancer.py)
- [resemble_enhance/enhancer/lcfm/cfm.py](resemble_enhance/enhancer/lcfm/cfm.py)

</details>



Latent Conditional Flow Matching (LCFM) is a core component of the Resemble Enhance system that transforms degraded audio spectrograms into enhanced versions. It serves as the mathematical engine behind the enhancer module, employing generative modeling techniques to map between noisy and clean audio representations.

For information about how LCFM integrates into the overall enhancement pipeline, see [Denoiser and Enhancer Pipeline](#3.1).

## Core Concepts

LCFM combines an autoencoder architecture with conditional flow matching to create a powerful generative model for audio enhancement. It operates by:

1. Encoding input mel-spectrograms into a compact latent representation
2. Applying a learned transformation to this latent representation using conditional flow matching
3. Decoding the transformed latent representation back into an enhanced mel-spectrogram

The advantage of this approach is that it operates in a compressed latent space, making the transformation more computationally efficient while helping the model generalize better to different types of audio degradation.

```mermaid
graph TD
    Input["Input Mel-Spectrogram"] --> IRMAE_Encoder["IRMAE Encoder"]
    IRMAE_Encoder --> LatentRepresentation["Latent Representation (ψ0/ψ1)"]
    LatentRepresentation --> CFM["Conditional Flow Matching"]
    CFM --> EnhancedLatent["Enhanced Latent Representation"]
    EnhancedLatent --> IRMAE_Decoder["IRMAE Decoder"]
    IRMAE_Decoder --> EnhancedMel["Enhanced Mel-Spectrogram"]
```

Sources:
- [resemble_enhance/enhancer/enhancer.py:43-57]()
- [resemble_enhance/enhancer/lcfm/cfm.py:236-371]()

## Architecture

The LCFM architecture consists of two primary components:

1. **IRMAE (Input-Reconstructing Mean Absolute Error)**: An autoencoder that compresses the input mel-spectrogram into a latent representation and reconstructs it.
2. **CFM (Conditional Flow Matching)**: A generative model that learns to transform latent representations of degraded audio into latent representations of clean audio.

```mermaid
classDiagram
    class LCFM {
        +IRMAE irmae
        +CFM cfm
        +z_scale
        +forward(x_mel, y_mel, ψ0)
        +set_mode_(mode)
        +eval_tau_(tau)
    }
    
    class IRMAE {
        +input_dim
        +output_dim
        +latent_dim
        +encode(x)
        +decode(z)
        +forward(x)
    }
    
    class CFM {
        +cond_dim
        +output_dim
        +solver
        +net
        +emb
        +sample(x, ψ0)
        +compute_losses(x, y, ψ0)
    }
    
    class Solver {
        +method
        +nfe
        +solve(f, ψ0, t0, t1)
        +configurate_(nfe, method)
    }
    
    LCFM *-- IRMAE : contains
    LCFM *-- CFM : contains
    CFM *-- Solver : contains
```

In the `Enhancer` class, LCFM is initialized with both IRMAE and CFM components:

```
self.lcfm = LCFM(
    IRMAE(
        input_dim=n_mels,
        output_dim=vocoder_input_dim,
        latent_dim=latent_dim,
    ),
    CFM(
        cond_dim=n_mels,
        output_dim=self.hp.lcfm_latent_dim,
        solver_nfe=self.hp.cfm_solver_nfe,
        solver_method=self.hp.cfm_solver_method,
        time_mapping_divisor=self.hp.cfm_time_mapping_divisor,
    ),
    z_scale=self.hp.lcfm_z_scale,
)
```

Sources:
- [resemble_enhance/enhancer/enhancer.py:43-57]()
- [resemble_enhance/enhancer/lcfm/cfm.py:236-257]()

## Conditional Flow Matching

Conditional Flow Matching (CFM) is the core generative modeling technique used in LCFM. It learns a transformation from a prior distribution (typically Gaussian noise) to the data distribution through a continuous-time process described by an ordinary differential equation (ODE).

```mermaid
flowchart TD
    subgraph "CFM Process"
        Condition["Conditioning Input (x)"] --> Net["Neural Network (WN)"]
        
        Prior["Prior Distribution\n(ψ0)"] --> ODESolver["ODE Solver"]
        
        Time["Time Parameter (t)"] --> TimeEmb["Sinusoidal Time Embedding"]
        TimeEmb --> Net
        
        Net --> VelocityField["Velocity Field (v)"]
        VelocityField --> ODESolver
        
        ODESolver --> EnhancedLatent["Enhanced Latent (ψ1)"]
    end
```

The key components of the CFM implementation are:

1. **Neural Network**: A WaveNet-inspired architecture (WN) that models the velocity field of the ODE.
2. **Time Embedding**: A sinusoidal embedding that converts the time parameter into a feature vector.
3. **ODE Solver**: A numerical solver that integrates the ODE to perform the transformation.

The mathematical process can be summarized as:

- Start with a random noise sample ψ0 (or a conditioned noise)
- Define a velocity field v(ψt, x, t) that guides the evolution from noise to data
- Integrate along this field from t=0 to t=1 to obtain the enhanced representation ψ1

Sources:
- [resemble_enhance/enhancer/lcfm/cfm.py:236-371]()
- [resemble_enhance/enhancer/lcfm/cfm.py:273-327]()

## Numerical Solver

The ODE solver is a crucial component of CFM. It numerically integrates the ODE to transform the latent representation. The solver supports three numerical methods:

| Method | Description | Computational Cost | Accuracy |
|--------|-------------|-------------------|----------|
| Euler | First-order method with a single step | Low | Low |
| Midpoint | Second-order method using an intermediate evaluation | Medium | Medium |
| RK4 (Runge-Kutta 4) | Fourth-order method using four evaluations per step | High | High |

```mermaid
flowchart TD
    subgraph "Solver Implementation"
        Initial["Initial State (ψ0)"] --> Method{"Solver Method"}
        Method -->|"euler"| Euler["_euler_step()"]
        Method -->|"midpoint"| Midpoint["_midpoint_step()"]
        Method -->|"rk4"| RK4["_rk4_step()"]
        
        Euler --> Iteration["Next Iteration"]
        Midpoint --> Iteration
        RK4 --> Iteration
        
        Iteration -->|"i < n_steps"| Method
        Iteration -->|"i = n_steps"| Final["Final State (ψ1)"]
    end
```

The solver's behavior can be configured through:
- `nfe`: Number of function evaluations - controls the granularity of the numerical integration
- `method`: The numerical method to use (euler, midpoint, rk4)
- `time_mapping_divisor`: Controls the exponential decay mapping of time steps

Sources:
- [resemble_enhance/enhancer/lcfm/cfm.py:23-217]()
- [resemble_enhance/enhancer/lcfm/cfm.py:113-126]()
- [resemble_enhance/enhancer/lcfm/cfm.py:188-217]()

## Integration with the Enhancer

The LCFM model is integrated into the Enhancer class, which orchestrates the entire enhancement process:

```mermaid
sequenceDiagram
    participant User
    participant E as "Enhancer"
    participant N as "Normalizer"
    participant M as "MelSpectrogram"
    participant D as "Denoiser"
    participant L as "LCFM"
    participant V as "Vocoder"
    
    User->>E: forward(x, y, z)
    Note over E: x: mix wavs, y: clean wavs, z: distorted wavs
    
    E->>E: Normalize wavs
    E->>M: to_mel(x)
    M-->>E: x_mel
    E->>N: normalizer(x_mel)
    N-->>E: x_mel_original
    
    alt If CFM mode and denoising is enabled
        E->>D: _may_denoise(x, z)
        D-->>E: x_denoised
        E->>M: to_mel(x_denoised)
        M-->>E: x_mel_denoised
        E->>N: normalizer(x_mel_denoised)
        N-->>E: x_mel_denoised_normalized
        E->>E: Mix original and denoised with lambda
    end
    
    alt If target is provided
        E->>M: to_mel(y)
        M-->>E: y_mel
        E->>N: normalizer(y_mel)
        N-->>E: y_mel_normalized
    end
    
    E->>L: lcfm(x_mel_denoised, y_mel_normalized, ψ0)
    L-->>E: lcfm_decoded
    
    E->>V: vocoder(lcfm_decoded, y)
    V-->>E: enhanced_audio
    
    E-->>User: enhanced_audio
```

The Enhancer provides a configuration method to adjust LCFM's behavior during inference:

```python
def configurate_(self, nfe, solver, lambd, tau):
    """
    Args:
        nfe: number of function evaluations
        solver: solver method
        lambd: denoiser strength [0, 1]
        tau: prior temperature [0, 1]
    """
    self.lcfm.cfm.solver.configurate_(nfe, solver)
    self.lcfm.eval_tau_(tau)
    self._eval_lambd = lambd
```

This allows fine-tuning the enhancement process through parameters:

| Parameter | Description | Effect |
|-----------|-------------|--------|
| nfe | Number of function evaluations | Higher values give better quality but are more computationally expensive |
| solver | Numerical method | Affects accuracy and computational cost |
| lambd | Denoiser strength [0, 1] | Controls how much denoising is applied before enhancement |
| tau | Prior temperature [0, 1] | Affects the diversity/randomness of the generated samples |

Sources:
- [resemble_enhance/enhancer/enhancer.py:133-143]()
- [resemble_enhance/enhancer/enhancer.py:145-198]()

## Flow Matching Process

The core of the CFM implementation is the transformation between probability distributions using a continuous flow. During training, this process works as follows:

```mermaid
flowchart TD
    subgraph "Training Process"
        x["Conditioning Input (x)"] --> Losses["compute_losses()"]
        y["Target Output (y)"] --> Losses
        ψ0["Optional Prior (ψ0)"] --> Losses
        
        Losses --> RandomTime["Random time t ∈ [0,1]"]
        RandomTime --> Perturb["_to_ψt(ψ1=y, t=t, ψ0=ψ0)"]
        Perturb --> ψt["Current State (ψt)"]
        
        ψt --> PredictV["_to_v(ψt=ψt, x=x, t=t)"]
        PredictV --> v["Predicted Velocity (v)"]
        
        y --> ComputeU["_to_u(ψ1=y, ψ0=ψ0)"]
        ComputeU --> u["Target Velocity (u)"]
        
        v --> L1Loss["L1 Loss"]
        u --> L1Loss
    end
```

During inference, the process works by solving the ODE:

```mermaid
flowchart TD
    subgraph "Inference Process"
        x["Conditioning Input (x)"] --> Sample["sample() method"]
        ψ0["Random or Conditioned Prior"] --> Sample
        
        Sample --> Solver["solver.solve()"]
        
        Solver --> TimeSteps["Generate time steps"]
        TimeSteps --> Loop["For each time step"]
        
        Loop --> VelocityField["Compute velocity field v"]
        VelocityField --> UpdateState["Update state using solver step"]
        UpdateState --> Loop
        
        Loop --> ψ1["Final Enhanced State (ψ1)"]
    end
```

Sources:
- [resemble_enhance/enhancer/lcfm/cfm.py:329-350]()
- [resemble_enhance/enhancer/lcfm/cfm.py:352-364]()

## Training and Inference Considerations

LCFM has two distinct training modes:

1. **CFM mode**: The full pipeline, where both the autoencoder and the flow matching components are trained
2. **Autoencoder only mode**: Only the autoencoder components are trained, typically used as a first stage

During inference, several factors affect the quality and computational cost:

| Factor | Impact |
|--------|--------|
| Number of function evaluations (nfe) | More steps provide better quality at the cost of slower inference |
| Solver method | More advanced methods (RK4) provide better quality but require more computation per step |
| Denoiser strength (lambd) | Higher values apply more denoising, which can help with very noisy inputs but may lose details |
| Prior temperature (tau) | Affects the randomness in the generation process |
| Gaussian vs. conditional prior | Using the input as a prior condition (rather than pure Gaussian noise) can preserve more details |

Sources:
- [resemble_enhance/enhancer/enhancer.py:183-191]()
- [resemble_enhance/enhancer/lcfm/cfm.py:258-264]()

## Summary

Latent Conditional Flow Matching is a sophisticated generative enhancement technique that:

1. Works in a compressed latent space for computational efficiency
2. Uses continuous normalizing flows to transform between distributions
3. Leverages numerical ODE solving to perform this transformation
4. Provides configurable parameters to control the quality-speed trade-off

This approach allows Resemble Enhance to perform high-quality audio enhancement with tunable parameters for different use cases and computational constraints.

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/enhancer_stage1.yaml](config/enhancer_stage1.yaml)
- [config/enhancer_stage2.yaml](config/enhancer_stage2.yaml)
- [resemble_enhance/enhancer/hparams.py](resemble_enhance/enhancer/hparams.py)

</details>



This document provides detailed information about the configuration parameters available for the Resemble Enhance system's enhancer module. These parameters control various aspects of the audio enhancement process, including the solver behavior, Latent Conditional Flow Matching (LCFM), vocoder settings, and training configuration. For information about the LCFM algorithm itself, see [Latent Conditional Flow Matching](#4.1). For details on the training process, see [Training Process](#6.1).

## Parameter Overview

The enhancer module's behavior is controlled by a set of parameters defined in the `HParams` dataclass. These parameters affect both inference and training.

```mermaid
flowchart TD
    subgraph "Configuration Parameters"
        direction LR
        subgraph "Solver Parameters"
            cfm_solver_method["cfm_solver_method"]
            cfm_solver_nfe["cfm_solver_nfe"]
            cfm_time_mapping_divisor["cfm_time_mapping_divisor"]
        end
        
        subgraph "LCFM Parameters"
            lcfm_latent_dim["lcfm_latent_dim"]
            lcfm_training_mode["lcfm_training_mode"]
            lcfm_z_scale["lcfm_z_scale"]
            force_gaussian_prior["force_gaussian_prior"]
        end
        
        subgraph "Vocoder Parameters"
            univnet_nc["univnet_nc"]
            vocoder_extra_dim["vocoder_extra_dim"]
        end
        
        subgraph "Training Parameters"
            gan_training_start_step["gan_training_start_step"]
            enhancer_stage1_run_dir["enhancer_stage1_run_dir"]
            denoiser_run_dir["denoiser_run_dir"]
        end
    end
    
    subgraph "System Components"
        direction LR
        Solver["Solver"]
        LCFM["Latent Conditional Flow Matching"]
        Vocoder["UnivNet Vocoder"]
        Training["Training System"]
    end
    
    cfm_solver_method --> Solver
    cfm_solver_nfe --> Solver
    cfm_time_mapping_divisor --> Solver
    
    lcfm_latent_dim --> LCFM
    lcfm_training_mode --> LCFM
    lcfm_z_scale --> LCFM
    force_gaussian_prior --> LCFM
    
    univnet_nc --> Vocoder
    vocoder_extra_dim --> Vocoder
    
    gan_training_start_step --> Training
    enhancer_stage1_run_dir --> Training
    denoiser_run_dir --> Training
```

Sources: [resemble_enhance/enhancer/hparams.py:1-28]()

## Core Parameters Table

The following table summarizes the core parameters of the enhancer module:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `cfm_solver_method` | "midpoint" | Numerical solver method for CFM, options include "midpoint", "euler", "rk4" |
| `cfm_solver_nfe` | 64 | Number of Function Evaluations for the solver |
| `cfm_time_mapping_divisor` | 4 | Divisor for time mapping in CFM |
| `lcfm_latent_dim` | 64 | Dimensionality of the latent space in LCFM |
| `lcfm_training_mode` | "ae" | Training mode for LCFM, options are "ae" (autoencoder) or "cfm" |
| `lcfm_z_scale` | 5 | Scaling factor for latent vectors |
| `univnet_nc` | 96 | Channel count for UnivNet vocoder |
| `vocoder_extra_dim` | 32 | Extra dimensions used in the vocoder |
| `force_gaussian_prior` | False | Forces Gaussian prior for training stability |

Sources: [resemble_enhance/enhancer/hparams.py:9-27]()

## Parameter Groups in Detail

### Solver Parameters

The solver parameters control the numerical solver used in the Conditional Flow Matching (CFM) process:

1. **cfm_solver_method** (default: "midpoint")
   - Controls which numerical method is used to solve the ordinary differential equations in CFM
   - Valid values: "midpoint", "euler", "rk4" (Runge-Kutta 4)
   - "midpoint" provides a good balance between accuracy and computational cost
   - "euler" is faster but less accurate
   - "rk4" is more accurate but computationally more expensive

2. **cfm_solver_nfe** (default: 64)
   - Number of Function Evaluations for the solver
   - Higher values lead to more accurate solutions but slower processing
   - Lower values are faster but may produce lower quality results
   - This parameter has a significant impact on inference speed

3. **cfm_time_mapping_divisor** (default: 4)
   - Divisor used in time mapping calculations for CFM
   - Affects how time is discretized in the solver

```mermaid
flowchart LR
    subgraph "Solver Configuration"
        direction TB
        method["cfm_solver_method\n(midpoint, euler, rk4)"]
        nfe["cfm_solver_nfe\n(Number of Function Evaluations)"]
        div["cfm_time_mapping_divisor\n(Time Discretization)"]
    end
    
    subgraph "Solver Implementation"
        direction TB
        solver["Solver Class"]
        euler["_euler_step()"]
        midpoint["_midpoint_step()"]
        rk4["_rk4_step()"]
        solve["solve(f, ψ0, t0, t1)"]
    end
    
    method --> solver
    nfe --> solve
    div --> solve
    
    solver --> euler
    solver --> midpoint
    solver --> rk4
    solver --> solve
```

Sources: [resemble_enhance/enhancer/hparams.py:9-11]()

### Latent Conditional Flow Matching (LCFM) Parameters

The LCFM parameters control the behavior of the Latent Conditional Flow Matching algorithm:

1. **lcfm_latent_dim** (default: 64)
   - Dimensionality of the latent space in LCFM
   - Higher values can capture more information but increase model size and computation

2. **lcfm_training_mode** (default: "ae")
   - Controls the training mode for LCFM
   - "ae": Autoencoder mode, used in first stage of training
   - "cfm": Conditional Flow Matching mode, used in second stage of training

3. **lcfm_z_scale** (default: 5)
   - Scaling factor for latent vectors
   - Should be carefully tuned based on the distribution of latent vectors
   - Different values are often used for different training stages (5 for stage 1, 6 for stage 2)

4. **force_gaussian_prior** (default: False)
   - When enabled, forces a Gaussian prior which increases training stability
   - However, this also disables changes to the evaluation temperature (eval_tau)

```mermaid
flowchart TD
    subgraph "LCFM Parameters"
        latent_dim["lcfm_latent_dim\n(Default: 64)"]
        train_mode["lcfm_training_mode\n(ae or cfm)"]
        z_scale["lcfm_z_scale\n(Default: 5)"]
        prior["force_gaussian_prior\n(Default: False)"]
    end
    
    subgraph "LCFM Component"
        IRMAE["IRMAE\n(Invertible Representation\nMel-Autoencoder)"]
        CFM["CFM\n(Conditional Flow Matching)"]
        Forward["forward(x_mel, y_mel, ψ0)"]
    end
    
    latent_dim --> IRMAE
    latent_dim --> CFM
    train_mode --> IRMAE
    train_mode --> CFM
    z_scale --> CFM
    prior --> CFM
    
    IRMAE --> Forward
    CFM --> Forward
```

Sources: [resemble_enhance/enhancer/hparams.py:14-18, 27-28]()

### Vocoder Parameters

The vocoder parameters control the behavior of the UnivNet vocoder used to convert mel-spectrograms to audio:

1. **univnet_nc** (default: 96)
   - Channel count for UnivNet vocoder
   - Controls the capacity of the vocoder model

2. **vocoder_extra_dim** (default: 32)
   - Extra dimensions used in the vocoder
   - Provides additional information to the vocoder to improve quality

```mermaid
flowchart LR
    subgraph "Vocoder Parameters"
        nc["univnet_nc\n(Default: 96)"]
        extra_dim["vocoder_extra_dim\n(Default: 32)"]
    end
    
    subgraph "UnivNet Vocoder"
        Generator["Generator Network"]
        Mel["Mel-Spectrogram Input"]
        Audio["Audio Output"]
    end
    
    nc --> Generator
    extra_dim --> Generator
    Mel --> Generator
    Generator --> Audio
```

Sources: [resemble_enhance/enhancer/hparams.py:12-13, 19]()

### Training Parameters

The training parameters control aspects of the training process:

1. **gan_training_start_step** (default: 5,000 or None)
   - Step at which GAN training starts
   - None means GAN training is disabled
   - Can be used to stabilize initial training before introducing adversarial loss

2. **enhancer_stage1_run_dir** (default: None)
   - Directory containing the results of stage 1 training
   - Required for stage 2 training

3. **denoiser_run_dir** (default: None)
   - Directory containing the denoiser model
   - Used for integrated denoising during enhancement

```mermaid
flowchart TD
    subgraph "Training Parameters"
        gan_step["gan_training_start_step\n(Default: 5,000 or None)"]
        stage1_dir["enhancer_stage1_run_dir\n(Default: None)"]
        denoiser_dir["denoiser_run_dir\n(Default: None)"]
    end
    
    subgraph "Training Stages"
        Stage1["Stage 1: Autoencoder\n(lcfm_training_mode: ae)"]
        Stage2["Stage 2: CFM\n(lcfm_training_mode: cfm)"]
    end
    
    subgraph "Models"
        Denoiser["Denoiser Model"]
        Autoencoder["IRMAE Autoencoder"]
        CFM["Conditional Flow Matching"]
    end
    
    Stage1 --> |"Saves to"| stage1_dir
    stage1_dir --> Stage2
    denoiser_dir --> Denoiser
    gan_step --> Stage1
    gan_step --> Stage2
    
    Denoiser --> Stage1
    Denoiser --> Stage2
    Stage1 --> Autoencoder
    Stage2 --> CFM
```

Sources: [resemble_enhance/enhancer/hparams.py:21-24](), [config/enhancer_stage1.yaml:1-4](), [config/enhancer_stage2.yaml:1-8]()

## Configuration Examples

The Resemble Enhance system uses YAML configuration files to specify the parameters for different training stages. Here are examples of these configurations:

### Stage 1 Training Configuration

```yaml
lcfm_training_mode: ae
load_fg_only: true
batch_size_per_gpu: 16
denoiser_run_dir: runs/denoiser
```

In Stage 1, the system trains in autoencoder mode (`lcfm_training_mode: ae`), using only foreground (speech) data (`load_fg_only: true`). It uses a smaller batch size and requires a pre-trained denoiser.

Sources: [config/enhancer_stage1.yaml:1-4]()

### Stage 2 Training Configuration

```yaml
lcfm_training_mode: cfm
batch_size_per_gpu: 32
training_seconds: 3.0
gan_training_start_step: null
lcfm_z_scale: 6
praat_augment_prob: 0.2
denoiser_run_dir: runs/denoiser
enhancer_stage1_run_dir: runs/enhancer_stage1
```

In Stage 2, the system trains in conditional flow matching mode (`lcfm_training_mode: cfm`), using a larger batch size. It requires both a pre-trained denoiser and the autoencoder from Stage 1. Note that `lcfm_z_scale` is increased to 6 (from the default 5), and GAN training is disabled (`gan_training_start_step: null`).

Sources: [config/enhancer_stage2.yaml:1-8]()

## Parameter Effects During Inference

During inference, several parameters have significant effects on the quality and processing speed:

```mermaid
flowchart TD
    subgraph "Parameter Effects"
        nfe["cfm_solver_nfe\n(Number of Function Evaluations)"]
        method["cfm_solver_method\n(Solver Method)"]
        z_scale["lcfm_z_scale\n(Latent Scale)"]
        prior["force_gaussian_prior"]
    end
    
    subgraph "Quality vs. Speed Tradeoffs"
        Quality["Output Quality"]
        Speed["Processing Speed"]
        Stability["Stability"]
    end
    
    nfe --> |"Higher = Better quality,\nSlower processing"| Quality
    nfe --> |"Lower = Faster processing,\nLower quality"| Speed
    
    method --> |"rk4 = Best quality,\nSlowest processing"| Quality
    method --> |"euler = Fastest processing,\nLowest quality"| Speed
    method --> |"midpoint = Balanced\nquality and speed"| Quality
    method --> |"midpoint = Balanced\nquality and speed"| Speed
    
    z_scale --> |"Affects latent space distribution"| Quality
    
    prior --> |"True = More stable,\nLess flexible"| Stability
    prior --> |"False = More flexible,\nLess stable"| Stability
```

Sources: [resemble_enhance/enhancer/hparams.py:9-11, 17, 27-28]()

## Recommended Settings

Based on the default values and configuration examples, here are recommended settings for different use cases:

| Use Case | Recommended Settings |
|----------|---------------------|
| High Quality (slower) | `cfm_solver_method: "rk4"`, `cfm_solver_nfe: 128` |
| Balanced | `cfm_solver_method: "midpoint"`, `cfm_solver_nfe: 64` (default) |
| Fast Processing (lower quality) | `cfm_solver_method: "euler"`, `cfm_solver_nfe: 32` |
| Training Stage 1 | `lcfm_training_mode: "ae"`, `lcfm_z_scale: 5` |
| Training Stage 2 | `lcfm_training_mode: "cfm"`, `lcfm_z_scale: 6` |

Sources: [resemble_enhance/enhancer/hparams.py:1-28](), [config/enhancer_stage1.yaml:1-4](), [config/enhancer_stage2.yaml:1-8]()

---

# Page: Model Loading and Inference

# Model Loading and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/download.py](resemble_enhance/enhancer/download.py)
- [resemble_enhance/enhancer/inference.py](resemble_enhance/enhancer/inference.py)

</details>



This page documents the model loading and inference process in Resemble Enhance, explaining how pre-trained models are automatically downloaded, loaded into memory, and used for audio enhancement. This covers the technical implementation details of how models are fetched from remote repositories and the inference workflow. For information about the configuration parameters used during inference, see [Configuration Parameters](#4.2).

## Model Download System

Resemble Enhance provides a seamless model download system that automatically fetches pre-trained models from HuggingFace when needed. This system ensures users don't need to manually download large model files.

### Download Process

The download process is handled by the `download.py` module, which:

1. Defines a fixed run name for the model (`"enhancer_stage2"`)
2. Checks if model files already exist locally
3. Downloads missing files from HuggingFace
4. Returns the path to the local model directory

```mermaid
flowchart TD
    A["download() function called"] --> B["Define required model files:\n- hparams.yaml\n- ds/G/latest\n- ds/G/default/mp_rank_00_model_states.pt"]
    B --> C{"Check if files\nalready exist"}
    C -->|"Yes (cached)"| E["Return local path"]
    C -->|"No"| D["Download files from HuggingFace\n(ResembleAI/resemble-enhance)"]
    D --> E
```

Sources: [resemble_enhance/enhancer/download.py:21-30]()

### Model File Structure

The downloaded model files adhere to a specific structure:

```
model_repo/
└── enhancer_stage2/
    ├── hparams.yaml               # Model hyperparameters
    └── ds/
        └── G/                     # Generator model
            ├── latest             # Pointer to latest checkpoint
            └── default/
                └── mp_rank_00_model_states.pt  # Model weights
```

Sources: [resemble_enhance/enhancer/download.py:22-29]()

## Model Loading Process

The model loading process is optimized with Python's `@cache` decorator, which ensures that the model is loaded only once per runtime session for each unique combination of run directory and device.

### Loading Sequence

The `load_enhancer()` function performs the following steps:

1. Calls the download function to ensure model files are available
2. Loads hyperparameters from the YAML file
3. Instantiates an Enhancer model with these hyperparameters
4. Loads the model weights from the checkpoint file
5. Moves the model to the specified device (CPU or GPU)
6. Returns the ready-to-use model

```mermaid
flowchart TD
    A["load_enhancer(run_dir, device)"] --> B["Call download(run_dir)"]
    B --> C["Load hyperparameters\nHParams.load(run_dir)"]
    C --> D["Create Enhancer instance\nEnhancer(hp)"]
    D --> E["Load state dictionary\ntorch.load(checkpoint_path)"]
    E --> F["enhancer.load_state_dict(state_dict)"]
    F --> G["Move model to device\nenhancer.to(device)"]
    G --> H["Return enhancer model"]
```

Sources: [resemble_enhance/enhancer/inference.py:14-24]()

## Inference Process

Resemble Enhance provides two main inference functions: `denoise()` for noise removal only and `enhance()` for full audio enhancement.

### Denoising Inference

The `denoise()` function:

1. Loads the enhancer model using the cached loader
2. Extracts the denoiser component from the loaded enhancer
3. Runs inference using only the denoiser
4. Returns the denoised audio

```mermaid
sequenceDiagram
    participant User
    participant denoise as "denoise() function"
    participant load as "load_enhancer()"
    participant Enhancer as "Enhancer Model"
    participant inference as "inference() function"
    
    User->>denoise: denoise(dwav, sr, device)
    denoise->>load: load_enhancer(run_dir, device)
    load-->>denoise: enhancer
    denoise->>inference: inference(enhancer.denoiser, dwav, sr, device)
    inference-->>denoise: denoised audio
    denoise-->>User: Return denoised audio
```

Sources: [resemble_enhance/enhancer/inference.py:27-30]()

### Enhancement Inference

The `enhance()` function:

1. Validates input parameters (nfe, solver, lambd, tau)
2. Loads the enhancer model using the cached loader
3. Configures the model with the specified parameters
4. Runs inference using the full enhancer pipeline
5. Returns the enhanced audio

```mermaid
sequenceDiagram
    participant User
    participant enhance as "enhance() function"
    participant load as "load_enhancer()"
    participant Enhancer as "Enhancer Model"
    participant inference as "inference() function"
    
    User->>enhance: enhance(dwav, sr, device, nfe, solver, lambd, tau)
    enhance->>enhance: Validate parameters
    enhance->>load: load_enhancer(run_dir, device)
    load-->>enhance: enhancer
    enhance->>Enhancer: configurate_(nfe, solver, lambd, tau)
    enhance->>inference: inference(enhancer, dwav, sr, device)
    inference-->>enhance: enhanced audio
    enhance-->>User: Return enhanced audio
```

Sources: [resemble_enhance/enhancer/inference.py:33-41]()

## Code Entities and Their Relationships

The following diagram shows the key code entities involved in model loading and inference and their relationships:

```mermaid
classDiagram
    class download {
        +get_source_url(relpath)
        +get_target_path(relpath, run_dir)
        +download(run_dir)
    }
    
    class inference {
        +load_enhancer(run_dir, device)
        +denoise(dwav, sr, device, run_dir)
        +enhance(dwav, sr, device, nfe, solver, lambd, tau, run_dir)
    }
    
    class Enhancer {
        +HParams hp
        +denoiser
        +configurate_(nfe, solver, lambd, tau)
        +forward()
    }
    
    class HParams {
        +load(run_dir)
    }
    
    inference --> download : uses
    inference --> Enhancer : loads and configures
    Enhancer --> HParams : initialized with
```

Sources: [resemble_enhance/enhancer/inference.py:14-41](), [resemble_enhance/enhancer/download.py:11-30]()

## Inference Flow from User API to Model

This diagram illustrates how the user-facing API functions connect to the underlying model:

```mermaid
flowchart TD
    subgraph "User APIs"
        CLI["CLI\nresemble-enhance"]
        PythonAPI["Python API"]
        WebDemo["Web Demo\napp.py"]
    end
    
    subgraph "Inference Functions"
        denoise["denoise(dwav, sr, device)"]
        enhance["enhance(dwav, sr, device, nfe, solver, lambd, tau)"]
    end
    
    subgraph "Model Management"
        load_enhancer["load_enhancer(run_dir, device)"]
        download["download(run_dir)"]
    end
    
    subgraph "Model Components"
        Enhancer["Enhancer"]
        Denoiser["Enhancer.denoiser"]
        LCFM["Enhancer.lcfm"]
        UnivNet["Enhancer.vocoder"]
    end
    
    CLI --> denoise
    CLI --> enhance
    PythonAPI --> denoise
    PythonAPI --> enhance
    WebDemo --> denoise
    WebDemo --> enhance
    
    denoise --> load_enhancer
    enhance --> load_enhancer
    
    load_enhancer --> download
    load_enhancer --> Enhancer
    
    denoise --> Denoiser
    enhance --> Enhancer
    
    Enhancer --> Denoiser
    Enhancer --> LCFM
    Enhancer --> UnivNet
```

Sources: [resemble_enhance/enhancer/inference.py:14-41]()

## Parameter Validation

During inference, the `enhance()` function validates the following parameters:

| Parameter | Valid Range        | Description                                  | Default |
|-----------|-------------------|----------------------------------------------|---------|
| nfe       | 0 < nfe ≤ 128     | Number of function evaluations               | 32      |
| solver    | midpoint, rk4, euler | Solver algorithm for flow matching        | midpoint|
| lambd     | 0 ≤ lambd ≤ 1     | Denoiser strength parameter                  | 0.5     |
| tau       | 0 ≤ tau ≤ 1       | Temperature parameter for prior distribution | 0.5     |

Sources: [resemble_enhance/enhancer/inference.py:34-38]()

## Memory Efficiency Through Caching

The `@cache` decorator on the `load_enhancer()` function provides significant memory efficiency by ensuring that identical model instances aren't repeatedly loaded. This is particularly important for large models that would otherwise consume substantial memory.

```python
@cache
def load_enhancer(run_dir: str | Path | None, device):
    # Model loading code
```

This means that multiple calls to `denoise()` or `enhance()` with the same `run_dir` and `device` will reuse the same loaded model, reducing memory usage and improving performance.

Sources: [resemble_enhance/enhancer/inference.py:14-15]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/enhancer/__main__.py](resemble_enhance/enhancer/__main__.py)

</details>



This page documents the Command Line Interface (CLI) for Resemble Enhance, which provides a straightforward way to apply audio enhancement and denoising to speech files. The CLI allows users to process audio files in batch mode through the command line without writing any code.

For information about using the Python API directly, see the Enhancer Module documentation [Enhancer Module](#4). For information about the web interface, see [Web Demo](#7).

## Overview

The Resemble Enhance CLI is installed as the `resemble-enhance` command and serves as the primary interface for batch processing audio files. It supports both full enhancement (denoising + enhancement) and denoising-only modes, with various configurable parameters to fine-tune the process.

```mermaid
flowchart TD
    User["User"] -->|"executes"| Command["resemble-enhance command"]
    Command -->|"parses arguments"| ArgumentParser["Argument Parser"]
    ArgumentParser -->|"configures"| EnhancementPipeline["Enhancement Pipeline"]
    EnhancementPipeline -->|"processes files in"| InputDir["Input Directory"]
    EnhancementPipeline -->|"writes results to"| OutputDir["Output Directory"]
    
    subgraph "Processing Options"
        FullEnhancement["Full Enhancement\n(Denoising + Enhancement)"]
        DenoiseOnly["Denoising Only"]
    end
    
    ArgumentParser -->|"determines mode"| ProcessingOptions
    
    EnhancementPipeline -->|"uses"| ModelDownloader["Model Downloader"]
    ModelDownloader -->|"fetches from"| HuggingFace["HuggingFace Repository"]
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:13-129]()

## Installation

The CLI is automatically installed when you install the `resemble-enhance` package:

```bash
pip install resemble-enhance --upgrade
```

For the latest pre-release version:

```bash
pip install resemble-enhance --upgrade --pre
```

Sources: [README.md:15-26]()

## Basic Usage

### Full Enhancement (Denoising + Enhancement)

To enhance audio files:

```bash
resemble-enhance input_directory output_directory
```

This command processes all audio files in the input directory, applying both denoising and enhancement, and saves the processed files to the output directory.

### Denoising Only

To only remove noise without applying enhancement:

```bash
resemble-enhance input_directory output_directory --denoise_only
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:30-40]()

## Command Line Arguments

The CLI provides numerous arguments to customize the enhancement process:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `in_dir` | Path | (required) | Path to input audio folder |
| `out_dir` | Path | (required) | Output folder |
| `--run_dir` | Path | None | Path to a custom enhancer model. If None, uses the default pre-trained model |
| `--suffix` | str | ".wav" | Audio file suffix to process |
| `--device` | str | "cuda" | Device to use for computation (cuda/cpu) |
| `--denoise_only` | flag | False | Only apply denoising without enhancement |
| `--lambd` | float | 1.0 | Denoise strength for enhancement (0.0 to 1.0) |
| `--tau` | float | 0.5 | CFM prior temperature (0.0 to 1.0) |
| `--solver` | str | "midpoint" | Numerical solver to use (options: midpoint, rk4, euler) |
| `--nfe` | int | 64 | Number of function evaluations |
| `--parallel_mode` | flag | False | Enables multiple jobs to run in parallel by shuffling input and skipping existing outputs |

Sources: [resemble_enhance/enhancer/__main__.py:15-70]()

## Argument Details and Parameter Effects

### Enhancement Parameters

The enhancement quality and characteristics can be fine-tuned using several parameters:

```mermaid
flowchart LR
    subgraph "CLI Parameters"
        direction TB
        Lambd["--lambd\n(Denoiser Strength)"]
        Tau["--tau\n(CFM Temperature)"]
        Solver["--solver\n(Numerical Method)"]
        NFE["--nfe\n(Function Evaluations)"]
    end

    subgraph "Code Components"
        direction TB
        DenoiserModule["Denoiser Module"]
        LCFM["Latent Conditional\nFlow Matching"]
        CFMSolver["CFM Solver"]
    end

    Lambd -->|"controls"| DenoiserModule
    Tau -->|"configures"| LCFM
    Solver -->|"sets method in"| CFMSolver
    NFE -->|"sets iterations for"| CFMSolver

    DenoiserModule -->|"feeds into"| LCFM
    LCFM -->|"uses"| CFMSolver
    
    subgraph "Effect"
        direction TB
        Quality["Audio Quality"]
        Speed["Processing Speed"]
        Fidelity["Speech Fidelity"]
    end
    
    Lambd -->|"affects"| Fidelity
    Tau -->|"affects"| Quality
    Solver -->|"affects"| Quality
    NFE -->|"affects"| Quality
    NFE -->|"inversely affects"| Speed
```

Sources: [resemble_enhance/enhancer/__main__.py:42-65]()

#### Parameter Details

- **`--lambd` (0.0 to 1.0)**: Controls the denoising strength. Higher values apply stronger denoising.
  
- **`--tau` (0.0 to 1.0)**: Controls the CFM prior temperature, affecting how the enhancement model balances between preserving the original audio characteristics and applying enhancements.
  
- **`--solver`**: Selects the numerical solver method:
  - `midpoint`: Balanced between speed and accuracy (default)
  - `rk4`: Higher accuracy but slower (Runge-Kutta 4th order)
  - `euler`: Faster but less accurate
  
- **`--nfe`**: Number of function evaluations. Higher values typically yield better quality at the cost of slower processing.

### Device Selection

By default, the CLI uses CUDA for GPU acceleration. If CUDA is specified but not available, it automatically falls back to CPU:

```python
if device == "cuda" and not torch.cuda.is_available():
    print("CUDA is not available but --device is set to cuda, using CPU instead")
    device = "cpu"
```

Sources: [resemble_enhance/enhancer/__main__.py:76-78]()

### Parallel Processing Mode

The `--parallel_mode` flag enables a simple form of parallel processing, making it possible to run multiple CLI instances simultaneously on different subsets of files:

- When enabled, the order of file processing is randomized
- Already processed files (those that exist in the output directory) are skipped
- This allows multiple processes to work on the same input directory without conflicts

Sources: [resemble_enhance/enhancer/__main__.py:67-70](), [resemble_enhance/enhancer/__main__.py:86-98]()

## Processing Flow

The CLI processes files in the following sequence:

```mermaid
flowchart TD
    Start["Start CLI"] --> ParseArgs["Parse Command Line Arguments"]
    ParseArgs --> SetDevice["Set Processing Device\n(GPU/CPU)"]
    SetDevice --> FindFiles["Find Audio Files in Input Directory"]
    FindFiles --> ProcessFiles["Process Files Loop"]
    
    subgraph "For Each File"
        LoadAudio["Load Audio File"] --> CheckMode["Check Processing Mode"]
        CheckMode -->|"denoise_only=True"| DenoiseOnly["Apply Denoising Only"]
        CheckMode -->|"denoise_only=False"| FullEnhance["Apply Full Enhancement"]
        DenoiseOnly --> SaveResult["Save Result to Output Directory"]
        FullEnhance --> SaveResult
    end
    
    ProcessFiles --> ForEachFile
    ForEachFile --> DisplaySummary["Display Processing Summary"]
    
    subgraph "Full Enhancement"
        ApplyDenoiser["Apply Denoiser"] --> ConvertToMel["Convert to Mel-Spectrogram"]
        ConvertToMel --> ApplyLCFM["Apply Latent CFM"]
        ApplyLCFM --> ApplyVocoder["Apply UnivNet Vocoder"]
    end
    
    FullEnhance -.- FullEnhancement
```

Sources: [resemble_enhance/enhancer/__main__.py:80-125]()

## Examples

### Basic Enhancement

Process all WAV files in the input directory with default settings:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced
```

### Denoising Only

Remove noise from files without enhancing them:

```bash
resemble-enhance ~/audio/raw ~/audio/denoised --denoise_only
```

### Custom Enhancement Settings

Adjust enhancement quality with custom parameters:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced_custom --nfe 128 --solver rk4 --tau 0.7 --lambd 0.8
```

### Process MP3 Files

Process MP3 files instead of the default WAV files:

```bash
resemble-enhance ~/audio/raw ~/audio/enhanced --suffix .mp3
```

### Parallel Processing

Run multiple instances of the CLI in parallel:

```bash
# Terminal 1
resemble-enhance ~/audio/raw ~/audio/enhanced --parallel_mode

# Terminal 2
resemble-enhance ~/audio/raw ~/audio/enhanced --parallel_mode
```

Sources: [README.md:30-38](), [resemble_enhance/enhancer/__main__.py:13-129]()

## Debugging and Troubleshooting

The CLI provides progress information using a progress bar from the tqdm library. Upon completion, it displays a summary of the processed files and the total processing time.

If you encounter issues:

1. Verify your input files are in the correct format (default is WAV)
2. Ensure you have sufficient disk space for output files
3. For CUDA errors, try the CPU mode using `--device cpu`
4. Increase available memory by processing smaller batches of files

Sources: [resemble_enhance/enhancer/__main__.py:93-125]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/enhancer/train.py](resemble_enhance/enhancer/train.py)

</details>



This page provides a comprehensive guide to training custom models with the Resemble Enhance system. It covers the multi-stage training process, data preparation requirements, and implementation details. For information about using pre-trained models for inference, see [Command Line Interface](#5).

## Training Pipeline Overview

Resemble Enhance uses a multi-stage training pipeline to build effective speech enhancement models. The training process consists of three main stages:

```mermaid
flowchart TB
    subgraph "Data Preparation"
        FG["Foreground Speech\n(Clean Audio)"]
        BG["Background Non-Speech\n(Noise, Music, etc.)"]
        RIR["Room Impulse Responses\n(.npy files)"]
    end

    subgraph "Training Stages"
        D["Stage 1: Denoiser Warmup\n(Optional but Recommended)"]
        E1["Stage 2: Enhancer Stage 1\nAutoencoder & Vocoder Training"]
        E2["Stage 3: Enhancer Stage 2\nLatent CFM Training"]
    end

    subgraph "Outputs"
        DM["Denoiser Model\n(runs/denoiser)"]
        EM1["Enhancer Stage 1 Model\n(runs/enhancer_stage1)"]
        EM2["Enhancer Stage 2 Model\n(runs/enhancer_stage2)"]
    end

    FG --> D
    BG --> D
    RIR --> D
    D --> DM

    FG --> E1
    BG --> E1
    RIR --> E1
    DM -.-> E1
    E1 --> EM1

    FG --> E2
    BG --> E2
    RIR --> E2
    DM --> E2
    EM1 --> E2
    E2 --> EM2
```

Sources: [README.md:68-91]()</file>

## Data Preparation

Before training, you must prepare three types of datasets:

1. **Foreground Speech (fg)**: Clean speech recordings without noise or distortion
2. **Background Non-Speech (bg)**: Non-speech audio such as ambient noise, music, etc.
3. **Room Impulse Responses (rir)**: Used for realistic acoustic simulation

Organize your data according to the following directory structure:

```
data
├── fg
│   ├── 00001.wav
│   └── ...
├── bg
│   ├── 00001.wav
│   └── ...
└── rir
    ├── 00001.npy
    └── ...
```

The audio files should ideally be high-quality 44.1kHz recordings for optimal results. The system will use these datasets to create mixed training examples by combining foreground speech with background noise and room impulse responses.

Sources: [README.md:50-65]()

## Training Process

### Stage 1: Denoiser Warmup (Optional)

Although the denoiser can be trained jointly with the enhancer, a warmup training phase is recommended. This establishes a strong foundation for speech separation before enhancement.

```bash
python -m resemble_enhance.denoiser.train --yaml config/denoiser.yaml runs/denoiser
```

This command trains the denoiser model and saves it to the `runs/denoiser` directory.

### Stage 2: Enhancer Stage 1

The first stage of enhancer training focuses on the autoencoder and vocoder components. This stage learns to create high-quality audio reconstructions.

```bash
python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage1.yaml runs/enhancer_stage1
```

During this stage, the system trains in autoencoder mode (`lcfm_training_mode=ae`), where the model learns to reconstruct clean audio from clean inputs.

### Stage 3: Enhancer Stage 2

The second stage of enhancer training focuses on the latent conditional flow matching (LCFM) model, which is responsible for enhancing noisy or distorted audio.

```bash
python -m resemble_enhance.enhancer.train --yaml config/enhancer_stage2.yaml runs/enhancer_stage2
```

During this stage, the system trains in conditional flow matching mode (`lcfm_training_mode=cfm`), where the model learns to transform noisy audio representations into clean ones.

Sources: [README.md:68-91](), [resemble_enhance/enhancer/train.py:64-72]()

## Training Components and Data Flow

The following diagram illustrates the key components involved in the training process and how data flows through them:

```mermaid
flowchart TB
    subgraph "Training Data"
        FGW["fg_wavs\n(Clean Audio)"]
        BGW["bg_wavs\n(Background Noise)"]
        FGDW["fg_dwavs\n(Denoised Clean)"]
        BGDW["bg_dwavs\n(Denoised Background)"]
    end

    subgraph "Training Loop Components"
        TL["TrainLoop\n(train_loop)"]
        EG["Engine G\n(Enhancer Model)"]
        ED["Engine D\n(Discriminator)"]
        FG["feed_G\n(Generator Forward Pass)"]
        FD["feed_D\n(Discriminator Forward Pass)"]
        EF["eval_fn\n(Evaluation Function)"]
    end

    subgraph "Training Modes"
        AE["Autoencoder Mode\n(lcfm_training_mode=ae)"]
        CFM["CFM Mode\n(lcfm_training_mode=cfm)"]
    end

    subgraph "Outputs"
        LOSSES["Model Losses"]
        PREDS["Enhanced Predictions"]
        EVALS["Evaluation Samples"]
    end

    FGW --> AE
    FGW -- "Real Samples" --> FD
    
    FGW --> CFM
    FGDW --> CFM
    BGDW --> CFM
    
    AE --> FG
    CFM --> FG
    
    FG --> EG
    EG --> PREDS
    PREDS -- "Fake Samples" --> FD
    
    FG --> LOSSES
    FD --> LOSSES
    
    TL --> FG
    TL --> FD
    TL --> EF
    
    EF --> EVALS
```

Sources: [resemble_enhance/enhancer/train.py:127-139](), [resemble_enhance/enhancer/train.py:64-81]()

## Training Implementation Details

### TrainLoop and Model Engines

The training process is orchestrated by the `TrainLoop` class, which manages the training of both the generator (enhancer) and discriminator models. These models are wrapped in `Engine` objects that handle distributed training, checkpointing, and optimization.

```mermaid
classDiagram
    class TrainLoop {
        +run_dir: Path
        +train_dl: DataLoader
        +engine_G: Engine
        +engine_D: Engine
        +feed_G: Function
        +feed_D: Function
        +eval_fn: Function
        +run(max_steps)
        +save_checkpoint(tag)
    }
    
    class Engine {
        +model: Module
        +config_class: DeepSpeedConfig
        +ckpt_dir: Path
        +load_checkpoint()
        +global_step: int
    }
    
    class Enhancer {
        +lcfm: LCFM
        +univnet: UnivNet
        +denoiser: Denoiser
        +to_mel(x): Tensor
    }
    
    class Discriminator {
        +mpd: MPD
        +msd: MSD
    }
    
    TrainLoop --> "1" Engine : engine_G
    TrainLoop --> "1" Engine : engine_D
    Engine --> "1" Enhancer : model (G)
    Engine --> "1" Discriminator : model (D)
```

The training loop loads both the generator (Enhancer) and discriminator models and manages the alternating training process between them. GAN training begins after a specified number of steps (`gan_training_start_step`) to allow the generator to learn basic reconstruction first.

Sources: [resemble_enhance/enhancer/train.py:20-40](), [resemble_enhance/enhancer/train.py:127-139]()

### Training Modes

The enhancer model supports two training modes:

1. **Autoencoder Mode (`lcfm_training_mode=ae`)**: In this mode, the model is trained to reconstruct clean audio from clean inputs. This is used in Stage 1 to train the autoencoder and vocoder components.

2. **Conditional Flow Matching Mode (`lcfm_training_mode=cfm`)**: In this mode, the model is trained to transform noisy audio representations into clean ones. This is used in Stage 2 to train the latent CFM model.

The training mode determines the inputs provided to the model:

```python
# From train.py feed_G function
if hp.lcfm_training_mode == "ae":
    pred = engine(batch["fg_wavs"], batch["fg_wavs"])
elif hp.lcfm_training_mode == "cfm":
    alpha_fn = lambda: random.uniform(*hp.mix_alpha_range)
    mx_dwavs = mix_fg_bg(batch["fg_dwavs"], batch["bg_dwavs"], alpha=alpha_fn)
    pred = engine(mx_dwavs, batch["fg_wavs"], batch["fg_dwavs"])
```

Sources: [resemble_enhance/enhancer/train.py:64-72]()

### Evaluation During Training

During training, the `eval_fn` function periodically generates evaluation samples to monitor progress. These samples include:

1. Input audio (which may be clean or mixed with noise, depending on the training mode)
2. Predicted enhanced audio
3. Target (ground truth) audio
4. Mel spectrograms for visual comparison

These samples are saved to the evaluation directory with timestamps, allowing you to track improvement over time.

Sources: [resemble_enhance/enhancer/train.py:83-126]()

## Configuration Parameters

Each training stage has its own YAML configuration file:

1. `config/denoiser.yaml`: Configuration for the denoiser warmup
2. `config/enhancer_stage1.yaml`: Configuration for the first stage of enhancer training
3. `config/enhancer_stage2.yaml`: Configuration for the second stage of enhancer training

Important parameters include:

| Parameter | Description |
|-----------|-------------|
| `lcfm_training_mode` | Training mode ("ae" or "cfm") |
| `max_steps` | Maximum number of training steps |
| `gan_training_start_step` | Step at which to start training the discriminator |
| `mix_alpha_range` | Range for mixing foreground and background audio |
| `denoiser_run_dir` | Directory containing the pre-trained denoiser for stage 2 |
| `deepspeed_config` | Configuration for distributed training |

The configuration is loaded and saved automatically by the `HParams` class, ensuring consistency between training runs.

Sources: [resemble_enhance/enhancer/train.py:55-60]()

## Training Tips

1. **Data Quality**: Use high-quality audio recordings for training. The model's output quality heavily depends on the training data quality.

2. **Compute Resources**: Training requires significant computational resources, particularly GPU memory. Using distributed training with DeepSpeed can help manage memory requirements.

3. **Progressive Training**: Follow the three-stage process outlined above for best results. Each stage builds upon the previous one.

4. **Monitoring**: Regularly check the evaluation outputs during training to ensure the model is learning effectively. Look for clear improvements in audio quality and mel spectrograms.

5. **Checkpointing**: The system automatically saves checkpoints during training, which allows you to resume training if interrupted.

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/enhancer_stage1.yaml](config/enhancer_stage1.yaml)
- [config/enhancer_stage2.yaml](config/enhancer_stage2.yaml)
- [resemble_enhance/enhancer/train.py](resemble_enhance/enhancer/train.py)

</details>



This document explains the multi-stage training process for Resemble Enhance, a speech denoising and enhancement system. The training pipeline consists of three sequential stages, each building upon the previous one to create a complete audio enhancement solution. For details about the implementation of the training loop itself, see [Training Loop](#6.2), and for information about data augmentation techniques used during training, see [Data Augmentation](#6.3).

## Training Pipeline Overview

```mermaid
flowchart TD
    subgraph "Data Preparation"
        FG["Foreground Speech Dataset (fg)"]
        BG["Background Non-Speech Dataset (bg)"]
        RIR["Room Impulse Response Dataset (rir)"]
    end
    
    subgraph "Training Process"
        DenoiserTrain["Denoiser Training\n(Optional Warmup)"]
        EnhancerStage1["Enhancer Stage 1\n(Autoencoder & Vocoder)"]
        EnhancerStage2["Enhancer Stage 2\n(Latent CFM)"]
    end
    
    subgraph "Configuration"
        DenoiserConfig["denoiser.yaml"]
        EnhancerStage1Config["enhancer_stage1.yaml"]
        EnhancerStage2Config["enhancer_stage2.yaml"]
    end
    
    FG --> DenoiserTrain
    BG --> DenoiserTrain
    RIR --> DenoiserTrain
    
    DenoiserConfig --> DenoiserTrain
    DenoiserTrain --> |"Pre-trained Denoiser"| EnhancerStage1
    
    FG --> EnhancerStage1
    
    EnhancerStage1Config --> EnhancerStage1
    EnhancerStage1 --> |"Pre-trained Autoencoder & Vocoder"| EnhancerStage2
    
    FG --> EnhancerStage2
    BG --> EnhancerStage2
    
    DenoiserTrain --> |"Pre-trained Denoiser"| EnhancerStage2
    
    EnhancerStage2Config --> EnhancerStage2
    
    DenoiserTrain --> |"Saves to"| DenoiserModel["runs/denoiser"]
    EnhancerStage1 --> |"Saves to"| EnhancerStage1Model["runs/enhancer_stage1"]
    EnhancerStage2 --> |"Saves to"| EnhancerStage2Model["runs/enhancer_stage2"]
```

Sources: [config/enhancer_stage1.yaml](), [config/enhancer_stage2.yaml]()

## Data Preparation

Before beginning the training process, three types of datasets need to be prepared:

1. **Foreground Speech Dataset (fg)**: Clean speech samples used as ground truth targets for the models
2. **Background Non-Speech Dataset (bg)**: Non-speech audio samples such as noise, music, or ambient sounds
3. **Room Impulse Response Dataset (rir)**: Room impulse responses for simulating different acoustic environments

These datasets are used in different combinations throughout the training stages to create realistic training scenarios.

## Training Stages

### Stage 1: Denoiser Training (Warmup)

The denoiser model is trained first as a prerequisite for the enhancer stages. This model specifically learns to remove noise from speech recordings.

#### Purpose
- Provides a foundation for subsequent enhancer stages
- Creates a specialized model focused solely on removing noise from speech

#### Configuration and Settings
- Configured through `denoiser.yaml`
- Trained models are saved to the `runs/denoiser` directory
- Uses all three datasets: foreground speech, background noise, and room impulse responses

#### Dependencies
- No prior models required

Sources: [config/enhancer_stage1.yaml](), [config/enhancer_stage2.yaml]()

### Stage 2: Enhancer Stage 1 - Autoencoder Training

The first stage of enhancer training focuses on training an autoencoder and vocoder. This stage uses only the foreground (clean speech) data.

#### Purpose
- Autoencoder: Learns to encode and reconstruct clean speech in a compressed latent space
- Vocoder: Learns to convert mel-spectrograms back to high-quality waveforms

#### Configuration and Settings
- Configured through `enhancer_stage1.yaml`
- Training mode: `ae` (autoencoder)
- Batch size: 16 per GPU
- Output directory: `runs/enhancer_stage1`
- Only processes foreground data (`load_fg_only: true`)

```mermaid
flowchart LR
    subgraph "Enhancer Stage 1 Training"
        FG["fg_wavs"] --> Model["Enhancer.forward()\nfeed_G function\nMode: ae"]
        Model --> Output["pred"]
    end
    
    subgraph "Code Implementation"
        Code["if hp.lcfm_training_mode == 'ae':\n    pred = engine(batch['fg_wavs'], batch['fg_wavs'])"]
    end
    
    Code -.-> Model
    
    subgraph "Configuration"
        Config["enhancer_stage1.yaml\nlcfm_training_mode: ae\nload_fg_only: true\nbatch_size_per_gpu: 16\ndenoiser_run_dir: runs/denoiser"]
    end
    
    Config --> Model
```

During this stage, the `feed_G` function in the training script processes foreground waveforms and attempts to reconstruct them. The model learns to encode the audio into a latent representation and then decode it back to a waveform that matches the original as closely as possible.

Sources: [config/enhancer_stage1.yaml](), [resemble_enhance/enhancer/train.py:64-67]()

### Stage 3: Enhancer Stage 2 - Latent Conditional Flow Matching

The second stage of enhancer training focuses on training a Latent Conditional Flow Matching (LCFM) model. This model learns to transform noisy audio into clean audio in the latent space.

#### Purpose
- Trains a Conditional Flow Matching (CFM) model in the latent space
- Learns to map from noisy audio representations to clean audio representations

#### Configuration and Settings
- Configured through `enhancer_stage2.yaml`
- Training mode: `cfm` (conditional flow matching)
- Batch size: 32 per GPU
- Training segment length: 3.0 seconds
- PRAAT augmentation probability: 20%
- Output directory: `runs/enhancer_stage2`

```mermaid
flowchart LR
    subgraph "Data Preparation"
        FG["fg_dwavs"] --> Mix["mix_fg_bg()\nRandom alpha"]
        BG["bg_dwavs"] --> Mix
        Mix --> MixedAudio["mx_dwavs"]
    end
    
    subgraph "Model Training"
        MixedAudio --> Model["Enhancer.forward()\nfeed_G function\nMode: cfm"]
        FGOrig["fg_wavs"] --> Model
        FGDenoised["fg_dwavs"] --> Model
        Model --> Output["pred"]
    end
    
    subgraph "Code Implementation"
        Code["elif hp.lcfm_training_mode == 'cfm':\n    alpha_fn = lambda: random.uniform(*hp.mix_alpha_range)\n    mx_dwavs = mix_fg_bg(batch['fg_dwavs'], batch['bg_dwavs'], alpha=alpha_fn)\n    pred = engine(mx_dwavs, batch['fg_wavs'], batch['fg_dwavs'])"]
    end
    
    Code -.-> Mix
    Code -.-> Model
    
    subgraph "Configuration"
        Config["enhancer_stage2.yaml\nlcfm_training_mode: cfm\nbatch_size_per_gpu: 32\ntraining_seconds: 3.0\ndenoiser_run_dir: runs/denoiser\nenhancer_stage1_run_dir: runs/enhancer_stage1"]
    end
    
    Config --> Model
```

During this stage, the `feed_G` function mixes foreground denoised waveforms with background denoised waveforms to create noisy inputs. The model learns to transform these mixed, noisy inputs into clean speech outputs using conditional flow matching in the latent space established by the autoencoder from Stage 1.

Sources: [config/enhancer_stage2.yaml](), [resemble_enhance/enhancer/train.py:68-70]()

## Model Dependencies and Data Flow

The training process builds up a series of models that depend on each other:

```mermaid
flowchart TD
    subgraph "Model Dependencies"
        Denoiser["Denoiser\n(runs/denoiser)"]
        AE["Autoencoder\n(runs/enhancer_stage1)"]
        Vocoder["UnivNet Vocoder\n(runs/enhancer_stage1)"]
        LCFM["LCFM\n(runs/enhancer_stage2)"]
    end
    
    Denoiser -->|"Referenced in\nenhancer_stage1.yaml"| AE
    Denoiser -->|"Referenced in\nenhancer_stage2.yaml"| LCFM
    AE -->|"Referenced in\nenhancer_stage2.yaml"| LCFM
    Vocoder -->|"Referenced in\nenhancer_stage2.yaml"| LCFM
    
    subgraph "Configuration References"
        Stage1Config["enhancer_stage1.yaml\ndenoiser_run_dir: runs/denoiser"]
        Stage2Config["enhancer_stage2.yaml\ndenoiser_run_dir: runs/denoiser\nenhancer_stage1_run_dir: runs/enhancer_stage1"]
    end
    
    Stage1Config -.-> Denoiser
    Stage2Config -.-> Denoiser
    Stage2Config -.-> AE
    Stage2Config -.-> Vocoder
```

Sources: [config/enhancer_stage1.yaml](), [config/enhancer_stage2.yaml]()

## Training Modes and Data Flow

The following diagram illustrates how data flows through the system during the different training modes:

```mermaid
flowchart LR
    subgraph "Autoencoder Mode (Stage 1)"
        FG_AE["fg_wavs\n(Clean Speech)"] --> AE["Enhancer\n(ae mode)"]
        AE --> Recon["Reconstructed Speech"]
    end
    
    subgraph "CFM Mode (Stage 2)"
        FG_CFM["fg_wavs\n(Clean Speech)"] --> |"Target"| CFM["Enhancer\n(cfm mode)"]
        FGBG["Mixed fg_dwavs + bg_dwavs\n(Noisy Speech)"] --> |"Input"| CFM
        FGD["fg_dwavs\n(Denoised Speech)"] --> |"Condition"| CFM
        CFM --> Enhanced["Enhanced Speech"]
    end
    
    subgraph "Training Function"
        Code["def feed_G(engine: Engine, batch: dict[str, Tensor]):\n    if hp.lcfm_training_mode == 'ae':\n        pred = engine(batch['fg_wavs'], batch['fg_wavs'])\n    elif hp.lcfm_training_mode == 'cfm':\n        alpha_fn = lambda: random.uniform(*hp.mix_alpha_range)\n        mx_dwavs = mix_fg_bg(batch['fg_dwavs'], batch['bg_dwavs'], alpha=alpha_fn)\n        pred = engine(mx_dwavs, batch['fg_wavs'], batch['fg_dwavs'])"]
    end
    
    Code -.-> AE
    Code -.-> CFM
```

Sources: [resemble_enhance/enhancer/train.py:64-74]()

## Configuration Parameters

Each training stage has its own YAML configuration file with specific parameters:

### Stage 1: Denoiser Configuration
Configured through `denoiser.yaml` (not provided in the code samples)

### Stage 2: Enhancer Stage 1 Configuration

Key parameters in `enhancer_stage1.yaml`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lcfm_training_mode` | `ae` | Sets the training mode to autoencoder |
| `load_fg_only` | `true` | Only loads foreground (clean speech) data |
| `batch_size_per_gpu` | `16` | Number of samples per GPU during training |
| `denoiser_run_dir` | `runs/denoiser` | Directory containing the pretrained denoiser model |

### Stage 3: Enhancer Stage 2 Configuration

Key parameters in `enhancer_stage2.yaml`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `lcfm_training_mode` | `cfm` | Sets the training mode to conditional flow matching |
| `batch_size_per_gpu` | `32` | Number of samples per GPU during training |
| `training_seconds` | `3.0` | Length of audio segments used during training |
| `gan_training_start_step` | `null` | Disables GAN training (not used in stage 2) |
| `lcfm_z_scale` | `6` | Scaling factor for the latent space |
| `praat_augment_prob` | `0.2` | Probability of applying PRAAT augmentation |
| `denoiser_run_dir` | `runs/denoiser` | Directory containing the pretrained denoiser model |
| `enhancer_stage1_run_dir` | `runs/enhancer_stage1` | Directory containing the pretrained stage 1 models |

Sources: [config/enhancer_stage1.yaml](), [config/enhancer_stage2.yaml]()

## Training Loop Implementation

The actual training is managed by the `TrainLoop` class, which is initialized with the necessary components to run the training process:

```mermaid
flowchart TD
    subgraph "Training Loop Setup"
        TL["TrainLoop()\nInitialization"]
        Run["train_loop.run()\nMain Training Loop"]
    end
    
    subgraph "Input Parameters"
        RunDir["run_dir=args.run_dir"]
        TrainDL["train_dl=train_dl"]
        LoadG["load_G=partial(load_G, hp=hp)"]
        LoadD["load_D=partial(load_D, hp=hp)"]
        Device["device=args.device"]
        FeedG["feed_G=feed_G"]
        FeedD["feed_D=feed_D"]
        EvalFn["eval_fn=eval_fn"]
        GANStart["gan_training_start_step=hp.gan_training_start_step"]
    end
    
    RunDir --> TL
    TrainDL --> TL
    LoadG --> TL
    LoadD --> TL
    Device --> TL
    FeedG --> TL
    FeedD --> TL
    EvalFn --> TL
    GANStart --> TL
    
    TL --> Run
    
    subgraph "Code Reference"
        Code["train_loop = TrainLoop(\n    run_dir=args.run_dir,\n    train_dl=train_dl,\n    load_G=partial(load_G, hp=hp),\n    load_D=partial(load_D, hp=hp),\n    device=args.device,\n    feed_G=feed_G,\n    feed_D=feed_D,\n    eval_fn=eval_fn,\n    gan_training_start_step=hp.gan_training_start_step,\n)\n\ntrain_loop.run(max_steps=hp.max_steps)"]
    end
    
    Code -.-> TL
    Code -.-> Run
```

The training loop handles the mechanics of training, including:
- Loading and saving checkpoints
- Tracking and logging metrics
- Alternating between generator and discriminator training (for GAN-based training)
- Running periodic evaluations

For more details about the training loop implementation, see [Training Loop](#6.2).

Sources: [resemble_enhance/enhancer/train.py:127-139]()

---

# Page: Training Loop

# Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [resemble_enhance/enhancer/train.py](resemble_enhance/enhancer/train.py)
- [resemble_enhance/utils/train_loop.py](resemble_enhance/utils/train_loop.py)

</details>



This page documents the training loop implementation used by the Resemble Enhance system. It explains how generator and discriminator models are trained through an adversarial GAN-like process. For details on the overall training process, including data preparation and multi-stage training, see [Training Process](#6.1).

## Overview

The training loop in Resemble Enhance is a flexible mechanism that coordinates the training of generator (enhancer) and discriminator models. It handles data loading, model updates, checkpointing, evaluation, and distributed training. The implementation follows a GAN-like adversarial training pattern, where the generator creates enhanced audio and the discriminator learns to distinguish between real and enhanced samples.

The loop supports both autoencoder (AE) training and conditional flow matching (CFM) training modes, depending on the configuration.

Sources: [resemble_enhance/utils/train_loop.py:34-246](), [resemble_enhance/enhancer/train.py:19-140]()

## Architecture

### Training Loop Components

```mermaid
classDiagram
    class TrainLoop {
        +run_dir
        +train_dl
        +engine_G: Engine
        +engine_D: Engine
        +load_G: EngineLoader
        +load_D: EngineLoader
        +feed_G: GenFeeder
        +feed_D: DisFeeder
        +eval_fn: EvalFn
        +update_every: int
        +eval_every: int
        +backup_steps: tuple[int]
        +gan_training_start_step: int
        +run(max_steps)
        +save_checkpoint(tag)
    }

    class Engine {
        +module: torch.nn.Module
        +optimizer
        +lr_scheduler
        +train()
        +eval()
        +backward(loss)
        +step()
        +freeze_()
        +unfreeze_()
        +save_checkpoint(tag)
        +load_checkpoint()
    }

    class EngineLoader {
        <<Protocol>>
        +__call__(run_dir): Engine
    }

    class GenFeeder {
        <<Protocol>>
        +__call__(engine, batch): (Tensor, dict)
    }

    class DisFeeder {
        <<Protocol>>
        +__call__(engine, batch, fake): dict
    }

    class EvalFn {
        <<Protocol>>
        +__call__(engine, eval_dir): None
    }

    TrainLoop --> Engine: "manages"
    TrainLoop --> EngineLoader: "uses"
    TrainLoop --> GenFeeder: "uses"
    TrainLoop --> DisFeeder: "uses"
    TrainLoop --> EvalFn: "uses"
```

Sources: [resemble_enhance/utils/train_loop.py:20-46]()

### Integration with Enhancer Training

```mermaid
flowchart TD
    subgraph "Training Setup"
        HP["HParams"]
        RunDir["run_dir"]
        DataLoaders["create_dataloaders()"]
    end

    subgraph "Model Loaders"
        LoadG["load_G()"]
        LoadD["load_D()"]
    end

    subgraph "Model Feeders"
        FeedG["feed_G()"]
        FeedD["feed_D()"]
    end

    subgraph "Evaluation"
        EvalFn["eval_fn()"]
    end

    subgraph "Training Loop"
        TrainLoop["TrainLoop"]
        Run["run(max_steps)"]
    end

    HP --> LoadG
    HP --> LoadD
    HP --> DataLoaders
    RunDir --> TrainLoop
    DataLoaders --> TrainLoop
    LoadG --> TrainLoop
    LoadD --> TrainLoop
    FeedG --> TrainLoop
    FeedD --> TrainLoop
    EvalFn --> TrainLoop
    TrainLoop --> Run
```

Sources: [resemble_enhance/enhancer/train.py:43-139]()

## Key Components

### TrainLoop Class

The `TrainLoop` class coordinates the entire training process. Key attributes include:

- `run_dir`: Directory for saving model checkpoints and evaluation results
- `train_dl`: Data loader for training data
- `engine_G`: Engine for the generator model
- `engine_D`: Engine for the discriminator model (optional)
- `eval_every`: How often to run evaluation (in steps)
- `update_every`: How often to save checkpoints (in steps)
- `gan_training_start_step`: Step at which to start GAN training

Key methods:

- `run(max_steps)`: Main training loop
- `save_checkpoint(tag)`: Save model checkpoints

Sources: [resemble_enhance/utils/train_loop.py:36-104](), [resemble_enhance/utils/train_loop.py:104-234]()

### Model Loaders and Feeders

Model loaders and feeders are function protocols that define how models are loaded and used:

- `EngineLoader`: Loads a model and returns an Engine
- `GenFeeder`: Feeds data to the generator and returns predictions and losses
- `DisFeeder`: Feeds data to the discriminator and returns losses
- `EvalFn`: Evaluates the model and saves outputs

Sources: [resemble_enhance/utils/train_loop.py:20-33](), [resemble_enhance/enhancer/train.py:20-40](), [resemble_enhance/enhancer/train.py:64-74](), [resemble_enhance/enhancer/train.py:76-81](), [resemble_enhance/enhancer/train.py:83-125]()

## Training Process

### Training Loop Flow

```mermaid
flowchart TD
    Start["Start Training Loop"] --> Initialize["Initialize Models (G and D)"]
    Initialize --> LoadBatch["Load Batch"]
    LoadBatch --> TrainG["Train Generator (G)"]
    TrainG --> GANStarted{"GAN Training Started?"}
    
    GANStarted -->|"Yes"| FreezeD["Freeze Discriminator"]
    FreezeD --> FeedDwithG["Feed Discriminator with Generated Samples"]
    FeedDwithG --> BackpropG["Backprop Generator"]
    GANStarted -->|"No"| BackpropG
    
    BackpropG --> TrainD{"Train Discriminator?"}
    TrainD -->|"Yes"| UnfreezeD["Unfreeze Discriminator"]
    UnfreezeD --> FeedDReal["Feed Discriminator with Real & Fake Samples"]
    FeedDReal --> BackpropD["Backprop Discriminator"]
    BackpropD --> Checkpoint
    TrainD -->|"No"| Checkpoint
    
    Checkpoint --> Eval{"Evaluation Step?"}
    Eval -->|"Yes"| RunEval["Run Evaluation"]
    RunEval --> CheckStop
    Eval -->|"No"| CheckStop
    
    Checkpoint{"Checkpoint Step?"} -->|"Yes"| SaveCheckpoint["Save Checkpoint"]
    SaveCheckpoint --> CheckStop
    Checkpoint -->|"No"| CheckStop
    
    CheckStop{"Reached Max Steps?"} -->|"Yes"| End["End Training"]
    CheckStop -->|"No"| LoadBatch
```

Sources: [resemble_enhance/utils/train_loop.py:104-234]()

### Generator and Discriminator Interaction

```mermaid
sequenceDiagram
    participant TL as "TrainLoop"
    participant G as "Generator (Enhancer)"
    participant D as "Discriminator"
    participant DataLoader as "DataLoader"

    TL->>DataLoader: Get batch
    DataLoader-->>TL: Return batch
    TL->>G: feed_G(batch)
    G-->>TL: fake, losses_G
    
    alt GAN Training Active
        TL->>D: freeze_()
        TL->>D: feed_D(batch=None, fake=fake)
        D-->>TL: adv_losses
        TL->>G: backward(losses_G + adv_losses)
        TL->>G: step()
        TL->>D: unfreeze_()
        TL->>D: feed_D(batch=batch, fake=fake.detach())
        D-->>TL: losses_D
        TL->>D: backward(losses_D)
        TL->>D: step()
    else GAN Training Not Active
        TL->>G: backward(losses_G)
        TL->>G: step()
    end
```

Sources: [resemble_enhance/utils/train_loop.py:143-203]()

## Enhancer-Specific Integration

The enhancer module (`train.py`) provides specific implementations for the training loop components:

### Model Loading

The `load_G` and `load_D` functions load the Enhancer (generator) and Discriminator models, initializing them with the appropriate hyperparameters:

```python
def load_G(run_dir: Path, hp: HParams | None = None, training=True):
    # Load model and initialize Engine
    
def load_D(run_dir: Path, hp: HParams | None):
    # Load discriminator and initialize Engine
```

Sources: [resemble_enhance/enhancer/train.py:20-40]()

### Model Feeding

The `feed_G` function handles feeding data to the Enhancer model based on the training mode:

```python
def feed_G(engine: Engine, batch: dict[str, Tensor]):
    if hp.lcfm_training_mode == "ae":
        # Autoencoder mode
        pred = engine(batch["fg_wavs"], batch["fg_wavs"])
    elif hp.lcfm_training_mode == "cfm":
        # Conditional Flow Matching mode
        alpha_fn = lambda: random.uniform(*hp.mix_alpha_range)
        mx_dwavs = mix_fg_bg(batch["fg_dwavs"], batch["bg_dwavs"], alpha=alpha_fn)
        pred = engine(mx_dwavs, batch["fg_wavs"], batch["fg_dwavs"])
    # ...
```

Sources: [resemble_enhance/enhancer/train.py:64-74]()

The `feed_D` function handles feeding data to the Discriminator:

```python
def feed_D(engine: Engine, batch: dict | None, fake: Tensor):
    if batch is None:
        losses = engine(fake=fake)
    else:
        losses = engine(fake=fake, real=batch["fg_wavs"])
    return losses
```

Sources: [resemble_enhance/enhancer/train.py:76-81]()

### Evaluation Function

The enhancer's evaluation function (`eval_fn`) generates audio samples and spectrograms for the validation set:

```python
@torch.no_grad()
def eval_fn(engine: Engine, eval_dir, n_saved=10):
    # Generate and save audio and mel spectrograms
```

Sources: [resemble_enhance/enhancer/train.py:83-125]()

## Training Execution

The training loop is initialized and run with specific hyperparameters:

```python
train_loop = TrainLoop(
    run_dir=args.run_dir,
    train_dl=train_dl,
    load_G=partial(load_G, hp=hp),
    load_D=partial(load_D, hp=hp),
    device=args.device,
    feed_G=feed_G,
    feed_D=feed_D,
    eval_fn=eval_fn,
    gan_training_start_step=hp.gan_training_start_step,
)

train_loop.run(max_steps=hp.max_steps)
```

Sources: [resemble_enhance/enhancer/train.py:127-139]()

## Additional Features

### Checkpoint Management

The training loop handles checkpoint saving and loading, with support for:
- Regular checkpoints at specified intervals
- Backup checkpoints at specified steps
- Manual checkpoint saving via commands

Sources: [resemble_enhance/utils/train_loop.py:97-103](), [resemble_enhance/utils/train_loop.py:223-228]()

### Interactive Commands

The training loop supports interactive commands during training:
- `eval`: Trigger evaluation
- `save`: Save checkpoint
- `backup`: Create backup checkpoint
- `quit`: Pause training and save checkpoint

Sources: [resemble_enhance/utils/train_loop.py:210-228]()

### Distributed Training Support

The training loop is compatible with distributed training using DeepSpeed:
- Models are wrapped in `Engine` with DeepSpeed configuration
- Check for global leader when performing evaluation

Sources: [resemble_enhance/enhancer/train.py:25-26](), [resemble_enhance/enhancer/train.py:37-38](), [resemble_enhance/utils/train_loop.py:213]()

## Conclusion

The training loop in Resemble Enhance provides a flexible framework for training generator and discriminator models in a GAN-like setting. It handles the complexities of adversarial training, checkpointing, evaluation, and distributed training, allowing the enhancer module to focus on the specific model architecture and training objectives.

---

# Page: Data Augmentation

# Data Augmentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [resemble_enhance/data/distorter/custom.py](resemble_enhance/data/distorter/custom.py)

</details>



This page documents the data augmentation techniques used during training in the Resemble Enhance system. Data augmentation plays a critical role in improving model robustness and ensuring the trained models can effectively handle diverse acoustic conditions and audio quality variations. 

For information about the overall training process, see [Training Process](#6.1). For details on the training loop implementation, see [Training Loop](#6.2).

## Overview of Data Augmentation in Resemble Enhance

Data augmentation in Resemble Enhance creates diverse training examples by simulating various acoustic environments and degradation conditions. These augmented samples help the models generalize better to real-world scenarios.

```mermaid
flowchart TD
    subgraph "Input Data Sources"
        FG["Foreground Speech (fg/*.wav)"]
        BG["Background Non-speech (bg/*.wav)"]
        RIR["Room Impulse Responses (rir/*.npy)"]
    end

    subgraph "Augmentation Pipeline"
        direction LR
        CleanSpeech["Clean Speech Signal"]
        RIREffect["RandomRIR Effect"]
        NoiseEffect["RandomGaussianNoise Effect"]
        AugmentedSpeech["Augmented Speech Signal"]
        
        CleanSpeech --> RIREffect
        RIREffect --> NoiseEffect
        NoiseEffect --> AugmentedSpeech
    end

    subgraph "Model Training"
        DenoiserTraining["Denoiser Training"]
        EnhancerTraining["Enhancer Training"]
    end

    FG --> CleanSpeech
    BG --> NoiseEffect
    RIR --> RIREffect
    
    AugmentedSpeech --> DenoiserTraining
    AugmentedSpeech --> EnhancerTraining
```

Sources: [README.md:50-65](), [resemble_enhance/data/distorter/custom.py:17-85]()

## Data Requirements

For effective data augmentation, Resemble Enhance requires three distinct datasets:

1. **Foreground Speech Dataset**: Clean speech recordings
2. **Background Non-speech Dataset**: Environmental sounds, music, and other non-speech audio
3. **Room Impulse Response (RIR) Dataset**: Acoustic impulse responses from various environments

These datasets should be organized in the following directory structure:

```
data
├── fg
│   ├── 00001.wav
│   └── ...
├── bg
│   ├── 00001.wav
│   └── ...
└── rir
    ├── 00001.npy
    └── ...
```

Sources: [README.md:50-65]()

## Core Augmentation Techniques

Resemble Enhance implements two primary augmentation techniques:

### 1. Room Impulse Response (RIR) Augmentation

Room Impulse Response augmentation simulates how audio would sound in different acoustic environments by convolving the clean speech with impulse responses from various physical spaces.

```mermaid
flowchart LR
    subgraph "RandomRIR Class"
        direction TB
        Input["Input Audio Signal"]
        Resample1["Resample to RIR rate"]
        LoadRIR["Load random RIR file"]
        Convolve["Convolve signal with RIR"]
        Normalize["Normalize to avoid clipping"]
        Resample2["Resample back to original rate"]
        Output["Augmented Audio Signal"]
        
        Input --> Resample1
        LoadRIR --> Convolve
        Resample1 --> Convolve
        Convolve --> Normalize
        Normalize --> Resample2
        Resample2 --> Output
    end
```

The `RandomRIR` class implements this augmentation by:
1. Resampling the input audio to match the RIR sample rate
2. Randomly selecting an impulse response from the RIR directory
3. Convolving the audio with the selected RIR
4. Normalizing the result to avoid clipping
5. Resampling back to the original sample rate

Sources: [resemble_enhance/data/distorter/custom.py:17-71]()

### 2. Gaussian Noise Augmentation

Gaussian noise augmentation adds random noise to the speech signal, simulating background noise and electronic interference.

```mermaid
flowchart LR
    subgraph "RandomGaussianNoise Class"
        direction TB
        Input["Input Audio Signal"]
        GenNoise["Generate random noise"]
        NormalizeEnergy["Normalize noise energy"]
        MixSignal["Mix signal with noise"]
        Output["Noise-augmented Signal"]
        
        Input --> MixSignal
        GenNoise --> NormalizeEnergy
        NormalizeEnergy --> MixSignal
        MixSignal --> Output
    end
```

The `RandomGaussianNoise` class:
1. Generates random Gaussian noise with the same shape as the input audio
2. Normalizes the noise energy to match the energy of the input signal
3. Mixes the original signal and noise using a random mixing coefficient (alpha)

Sources: [resemble_enhance/data/distorter/custom.py:74-85]()

## Implementation Details

### RandomRIR

The `RandomRIR` class is implemented as an `Effect` that can be applied to audio samples:

```python
@dataclass
class RandomRIR(Effect):
    rir_dir: Path | None
    rir_rate: int = 44_000
    rir_suffix: str = ".npy"
    deterministic: bool = False
```

Key parameters:
- `rir_dir`: Directory containing RIR files
- `rir_rate`: Sample rate of the RIR files (default: 44,000 Hz)
- `rir_suffix`: File extension of RIR files (default: ".npy")
- `deterministic`: If True, always uses the first RIR file (for debugging)

The core functionality is in the `apply` method, which:
1. Resamples the input audio to the RIR sample rate
2. Applies convolution with the selected RIR
3. Normalizes the output if necessary
4. Resamples back to the original sample rate
5. Handles length adjustments to maintain the original audio length

Sources: [resemble_enhance/data/distorter/custom.py:17-71]()

### RandomGaussianNoise

The `RandomGaussianNoise` class adds controlled random noise:

```python
class RandomGaussianNoise(Effect):
    def __init__(self, alpha_range=(0.8, 1)):
        super().__init__()
        self.alpha_range = alpha_range
```

Key parameter:
- `alpha_range`: Range for the mixing coefficient (default: 0.8-1.0)
  - Higher alpha values preserve more of the original signal
  - Lower alpha values add more noise

The `apply` method:
1. Generates random Gaussian noise
2. Normalizes the noise energy to match the input audio energy
3. Mixes the original signal and noise using a random alpha value

Sources: [resemble_enhance/data/distorter/custom.py:74-85]()

## Integration in the Training Pipeline

Data augmentation is integrated into the training pipeline of both the denoiser and enhancer components. The process follows this sequence:

```mermaid
flowchart TD
    subgraph "Training Data Flow"
        CleanSpeech["Clean Speech Sample"]
        DataLoader["Training Data Loader"]
        Augmentation["Apply Augmentations:
                    1. RandomRIR
                    2. RandomGaussianNoise"]
        TrainingPair["Training Pair (Augmented, Clean)"]
        ModelTraining["Model Training (Denoiser/Enhancer)"]
        
        CleanSpeech --> DataLoader
        DataLoader --> Augmentation
        Augmentation --> TrainingPair
        TrainingPair --> ModelTraining
    end
```

During training:
1. Clean speech samples are loaded from the foreground dataset
2. RIR augmentation is applied to simulate different acoustic environments
3. Gaussian noise augmentation is applied to add controlled background noise
4. The resulting augmented speech is paired with the original clean speech
5. These pairs are used to train the models to map from degraded to clean audio

The denoiser is trained to separate speech from noise, while the enhancer is trained to improve the overall speech quality.

Sources: [README.md:68-91]()

## Benefits for Model Performance

Data augmentation provides several key benefits:

1. **Improved Generalization**: Models learn to handle various acoustic conditions and noise types
2. **Reduced Overfitting**: Augmentation expands the effective training set size
3. **Domain Adaptation**: Helps models transfer knowledge to real-world scenarios
4. **Robustness**: Models become more resilient to variations in input audio quality

By combining RIR and noise augmentation, Resemble Enhance's models can effectively process audio with different:
- Reverberations and room acoustics
- Background noise levels
- Frequency responses
- Audio degradations

This results in more versatile and robust speech enhancement capabilities.

## Augmentation in Configuration

The data augmentation parameters can be configured in the YAML configuration files used for training:

| File | Purpose | Augmentation Settings |
|------|---------|----------------------|
| `config/denoiser.yaml` | Denoiser training | RIR directory, noise parameters |
| `config/enhancer_stage1.yaml` | Enhancer stage 1 training | Augmentation strength, RIR settings |
| `config/enhancer_stage2.yaml` | Enhancer stage 2 training | Advanced augmentation parameters |

Tuning these parameters allows controlling the intensity and variety of augmentation applied during training.

Sources: [README.md:68-91]()

---

# Page: Web Demo

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



The Web Demo is a browser-based interface for the Resemble Enhance audio enhancement system. It provides a user-friendly way to access the core denoising and enhancement functionality without writing code. This document explains the technical implementation of the web demo and how it integrates with the core enhancement engine.

For information about the underlying audio processing algorithms, see [Enhancer Module](#4) and [Denoiser and Enhancer Pipeline](#3.1).

## Implementation Overview

The Web Demo is built using [Gradio](https://gradio.app/), a Python library for creating web interfaces for machine learning models. The implementation is contained entirely in the [`app.py`]() file at the repository root.

```mermaid
graph TD
    subgraph "Web Demo Architecture"
        AppPy["app.py"]
        GradioInterface["Gradio Interface"]
        ProcessFunc["_fn Processing Function"]
    end
    
    subgraph "Core Components"
        EnhancerAPI["resemble_enhance.enhancer.inference"]
        DenoiseFunc["denoise()"]
        EnhanceFunc["enhance()"]
    end
    
    AppPy --> GradioInterface
    GradioInterface --> ProcessFunc
    ProcessFunc --> DenoiseFunc
    ProcessFunc --> EnhanceFunc
    DenoiseFunc --> EnhancerAPI
    EnhanceFunc --> EnhancerAPI
```

Sources: [app.py]()

## Access Methods

The Web Demo can be accessed in two ways:

1. **Hosted Version**: A publicly accessible version is available on HuggingFace Spaces at the URL referenced in the repository's README.

2. **Local Deployment**: Run locally by executing:
   ```bash
   python app.py
   ```

This launches a local web server (typically at http://127.0.0.1:7860) with the interface.

Sources: [README.md:40-46]()

## Technical Components

### Processing Function

The core functionality is implemented in the `_fn` function in [`app.py:13-30`](), which processes audio files with user-specified parameters:

```mermaid
flowchart TD
    Input["Input:\n- path: Audio file path\n- solver: ODE solver type\n- nfe: Number of function evaluations\n- tau: Prior temperature\n- denoising: Denoising flag"] --> ValidatePath{"path is None?"}
    
    ValidatePath -- "Yes" --> ReturnNull["Return None, None"]
    ValidatePath -- "No" --> NormalizeParams["Normalize parameters:\n- solver.lower()\n- int(nfe)\n- Set lambd based on denoising flag"]
    
    NormalizeParams --> LoadAudio["Load audio:\n- dwav, sr = torchaudio.load(path)\n- dwav = dwav.mean(dim=0) (mono conversion)"]
    
    LoadAudio --> ProcessAudio["Process audio:"]
    ProcessAudio --> Denoise["wav1, new_sr = denoise(dwav, sr, device)"]
    ProcessAudio --> Enhance["wav2, new_sr = enhance(dwav, sr, device, nfe, solver, lambd, tau)"]
    
    Denoise --> ConvertOutput["Convert tensors to numpy:"]
    Enhance --> ConvertOutput
    ConvertOutput --> ReturnResults["Return:\n(new_sr, wav1), (new_sr, wav2)"]
```

This function:
1. Validates input parameters
2. Loads audio using `torchaudio`
3. Processes the audio through both denoising and enhancement pathways
4. Converts the results to the format expected by Gradio
5. Returns both processed outputs for display

Sources: [app.py:13-30]()

### Gradio Interface Definition

The interface is defined in the `main` function in [`app.py:33-55`]():

```mermaid
classDiagram
    class GradioComponents {
        +inputs: List[GradioInput]
        +outputs: List[GradioOutput]
    }
    
    class GradioInput {
        +gr.Audio("Input Audio")
        +gr.Dropdown("CFM ODE Solver")
        +gr.Slider("CFM Number of Function Evaluations")
        +gr.Slider("CFM Prior Temperature")
        +gr.Checkbox("Denoise Before Enhancement")
    }
    
    class GradioOutput {
        +gr.Audio("Output Denoised Audio")
        +gr.Audio("Output Enhanced Audio")
    }
    
    class GradioInterface {
        +fn: _fn
        +title: "Resemble Enhance"
        +description: String
        +inputs: GradioInput
        +outputs: GradioOutput
        +launch()
    }
    
    GradioComponents <|-- GradioInput
    GradioComponents <|-- GradioOutput
    GradioInterface o-- GradioInput
    GradioInterface o-- GradioOutput
```

The interface defines:
1. Five input components for audio upload and parameter configuration
2. Two output components for displaying processed audio
3. Connection to the processing function
4. Interface configuration and server launch

Sources: [app.py:33-55]()

## Parameter Configuration

The Web Demo exposes the following parameters that control the enhancement process:

| Parameter | Type | Default | Range | Implementation Detail |
|-----------|------|---------|-------|----------------------|
| CFM ODE Solver | String | "Midpoint" | "Midpoint", "RK4", "Euler" | Passed directly to `enhance()` as `solver` |
| Number of Function Evaluations | Integer | 64 | 1-128 | Passed to `enhance()` as `nfe` |
| CFM Prior Temperature | Float | 0.5 | 0-1 | Passed to `enhance()` as `tau` |
| Denoise Before Enhancement | Boolean | False | True/False | Affects `lambd` value (0.9 if True, 0.1 if False) |

These parameters correspond directly to the configuration options available in the Enhancer module as described in [Configuration Parameters](#4.2).

Sources: [app.py:35-39]()

## Data Flow

The following sequence diagram illustrates the complete data flow through the Web Demo:

```mermaid
sequenceDiagram
    participant User
    participant GradioUI as "Gradio Interface"
    participant ProcessingFn as "_fn Function"
    participant TorchAudio
    participant EnhancerAPI as "resemble_enhance.enhancer.inference"
    
    User->>GradioUI: Upload audio & set parameters
    GradioUI->>ProcessingFn: Call with inputs
    
    ProcessingFn->>TorchAudio: Load audio file
    TorchAudio-->>ProcessingFn: Return audio tensor
    
    ProcessingFn->>EnhancerAPI: denoise(dwav, sr, device)
    EnhancerAPI-->>ProcessingFn: Return denoised audio (wav1, new_sr)
    
    ProcessingFn->>EnhancerAPI: enhance(dwav, sr, device, nfe, solver, lambd, tau)
    EnhancerAPI-->>ProcessingFn: Return enhanced audio (wav2, new_sr)
    
    ProcessingFn->>ProcessingFn: Convert tensors to numpy arrays
    ProcessingFn-->>GradioUI: Return (new_sr, wav1), (new_sr, wav2)
    GradioUI-->>User: Display processed audio
```

Sources: [app.py:13-30]()

## Technical Details

### Device Selection

The Web Demo automatically selects the processing device based on hardware availability:

```python
if torch.cuda.is_available():
    device = "cuda"
else:
    device = "cpu"
```

This allows the demo to leverage GPU acceleration when available, falling back to CPU processing when necessary.

Sources: [app.py:6-10]()

### Audio Processing Pipeline

The audio processing follows a two-path approach:

1. **Denoiser Path**: Applies only the denoising stage
   ```python
   wav1, new_sr = denoise(dwav, sr, device)
   ```

2. **Enhancer Path**: Applies the full enhancement pipeline with user-specified parameters
   ```python
   wav2, new_sr = enhance(dwav, sr, device, nfe=nfe, solver=solver, lambd=lambd, tau=tau)
   ```

This allows users to compare the results of denoising alone versus the complete enhancement process.

Sources: [app.py:24-25]()

### Parameter Handling

The `lambd` parameter, which controls denoising strength, is derived from the "Denoise Before Enhancement" checkbox:

```python
lambd = 0.9 if denoising else 0.1
```

A higher value (0.9) applies stronger denoising, while a lower value (0.1) applies minimal denoising, focusing more on the enhancement process.

Sources: [app.py:18]()

## Usage Example

When a user uploads an audio file and configures parameters in the interface, the following process occurs:

1. The Gradio interface collects all inputs and passes them to the `_fn` function
2. The audio is loaded and processed through both denoising and enhancement paths
3. Both outputs are displayed in the interface, allowing direct comparison

This provides an intuitive way to experiment with different enhancement parameters and immediately hear the results.

Sources: [app.py:13-55]()