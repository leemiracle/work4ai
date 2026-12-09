<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 3 System Architecture · fetched 2026-12-09 -->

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

