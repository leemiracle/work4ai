<!-- source: DeepWiki mcp.deepwiki.com · repo resemble-ai/resemble-enhance · page 1 Overview · fetched 2026-12-09 -->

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

