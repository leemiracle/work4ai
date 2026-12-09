# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-JA.md](README-JA.md)
- [README-ZH.md](README-ZH.md)
- [README.md](README.md)

</details>



Seed-VC is a zero-shot voice conversion system that allows users to transform one person's voice to sound like another's with minimal reference audio. This document provides a high-level introduction to the Seed-VC repository, explaining its capabilities and components. For detailed setup instructions, see [Installation and Setup](#1.1). For in-depth system architecture details, see [System Architecture Overview](#1.2).

## Key Capabilities

Seed-VC offers several voice conversion capabilities:

- **Zero-shot voice conversion**: Transform a source voice to match a target voice with just 1-30 seconds of reference audio, without any training.
- **Real-time voice conversion**: Convert voices with low latency (~300ms algorithm delay, ~100ms device delay), suitable for online meetings, gaming, and live streaming.
- **Singing voice conversion**: Convert singing voices while preserving musical qualities.
- **Fine-tuning**: Train on custom data with extremely low data requirements (minimum 1 utterance per speaker) and fast training times (as little as 2 minutes on a T4 GPU).

## System Overview

Seed-VC consists of several key components that work together to perform voice conversion:

```mermaid
flowchart TD
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Content Extraction"
        Source --> ContentEncoder["Content Encoder<br/>(XLSR/Whisper/ASTRAL)"]
        Target --> ContentEncoder
    end

    subgraph "Style Extraction"
        Target --> StyleEncoder["Style Encoder<br/>(CAMPPlus)"]
    end

    subgraph "Feature Extraction"
        Source --> F0Extractor["F0 Extractor<br/>(RMVPE)"]
        Target --> F0Extractor
    end
    
    subgraph "Voice Conversion Model"
        ContentEncoder --> VCModel["DiT (V1) / CFM+AR (V2)"]
        StyleEncoder --> VCModel
        F0Extractor --> |"Optional"| VCModel
    end
    
    subgraph "Audio Synthesis"
        VCModel --> Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
        Vocoder --> Output["Output Audio"]
    end
```

Sources: [README.md:8-12](), [README.md:38-45]()

### Model Versions

Seed-VC currently has two main model versions:

1. **V1 Models (DiT-based)**: Uses diffusion transformer models with different content encoders (XLSR or Whisper) for voice and singing voice conversion.
2. **V2 Models (CFM/AR-based)**: Uses ASTRAL-Quantization for speech tokenization with conditional flow matching and optional autoregressive modeling, offering better suppression of source speaker traits.

```mermaid
graph TD
    subgraph "V1 Architecture (DiT-based)"
        V1Source["Source Audio"] --> V1Content["Content Encoder<br/>(XLSR/Whisper)"]
        V1Target["Reference Audio"] --> V1Style["Style Encoder<br/>(CAMPPlus)"]
        V1Source --> V1F0["F0 Extraction<br/>(RMVPE)"]
        V1Content --> V1Diffusion["Diffusion Transformer<br/>(DiT)"]
        V1Style --> V1Diffusion
        V1F0 --> |"Optional"| V1Diffusion
        V1Diffusion --> V1Vocoder["Vocoder<br/>(HIFT/BigVGAN)"]
        V1Vocoder --> V1Output["Converted Audio"]
    end
    
    subgraph "V2 Architecture (CFM/AR-based)"
        V2Source["Source Audio"] --> V2Token["Speech Tokenizer<br/>(ASTRAL)"]
        V2Target["Reference Audio"] --> V2Token
        V2Target --> V2Style["Style Extraction"]
        V2Source --> V2F0["F0 Extraction<br/>(RMVPE)"]
        V2Token --> V2AR["AR Model<br/>(Optional for style/accent)"]
        V2AR --> V2CFM["Conditional Flow Matching<br/>(CFM)"]
        V2Style --> V2CFM
        V2F0 --> |"Optional"| V2CFM
        V2CFM --> V2Vocoder["Vocoder<br/>(BigVGAN)"]
        V2Vocoder --> V2Output["Converted Audio"]
    end
```

Sources: [README.md:38-45](), [README.md:79-95]()

## Available Model Variants

Seed-VC provides several pre-trained models for different purposes:

| Version | Model Name | Purpose | Content Encoder | Vocoder | Remarks |
|---------|------------|---------|----------------|---------|---------|
| V1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | XLSR-large | HIFT | Suitable for real-time voice conversion |
| V1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | Whisper-small | BigVGAN | Suitable for offline voice conversion |
| V1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | Whisper-small | BigVGAN | Strong zero-shot performance, singing voice conversion |
| V2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | ASTRAL-Quantization | BigVGAN | Best in suppressing source speaker traits |

Sources: [README.md:38-45]()

## User Interfaces

Seed-VC offers multiple interfaces for using the voice conversion system:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interfaces"]
        CLI --> InferenceV1["inference.py<br/>(V1 Model)"]
        CLI --> InferenceV2["inference_v2.py<br/>(V2 Model)"]
        
        WebUI["Web User Interfaces"]
        WebUI --> AppVC["app_vc.py<br/>(Voice Conversion)"]
        WebUI --> AppSVC["app_svc.py<br/>(Singing Voice Conversion)"]
        WebUI --> AppVCV2["app_vc_v2.py<br/>(V2 Voice Conversion)"]
        WebUI --> AppIntegrated["app.py<br/>(Integrated UI)"]
        
        RT["Real-Time Interface"]
        RT --> RealTimeGUI["real-time-gui.py<br/>(Low-latency VC)"]
    end
    
    Models["Voice Conversion Models"] --> CLI
    Models --> WebUI
    Models --> RT
```

Sources: [README.md:50-136]()

## Voice Conversion Process

The basic workflow for voice conversion in Seed-VC involves:

1. **Input**: Provide a source audio (to be converted) and a reference audio (target voice)
2. **Processing**: Extract content from source, style from reference, and optionally F0 (pitch) information
3. **Voice Conversion**: Apply diffusion model (V1) or CFM/AR model (V2) to transform the audio
4. **Output**: Generate the converted audio using a vocoder

For regular voice conversion, you can choose between V1 models (with various content encoders) or V2 models (with ASTRAL tokenization). For singing voice conversion, specialized V1 models with F0 conditioning are used. For real-time applications, the smaller and faster V1 model variants are recommended.

For detailed instructions on using these interfaces, see:
- [Command Line Interface](#3.1)
- [Web User Interface](#3.2)
- [Real-time Voice Conversion](#3.3)

Sources: [README.md:50-136]()

## Training Capabilities

Seed-VC supports fine-tuning on custom data to improve performance for specific speakers:

- **Minimum data requirement**: 1 utterance per speaker
- **Training speed**: As little as 100 steps (2 minutes on a T4 GPU)
- **Dataset flexibility**: Supports various audio formats and data organization

For detailed information on training and fine-tuning, see [Training and Fine-tuning](#5).

Sources: [README.md:162-217]()

## Functionality Summary

Seed-VC provides a comprehensive voice conversion system with the following key functionalities:

1. **Content preservation**: Maintains the linguistic content of the source audio
2. **Style transfer**: Adopts the timbre, speaking style, and voice characteristics of the reference audio
3. **Optional pitch control**: Can preserve or modify the pitch contour of the voice
4. **Multiple use cases**: Supports regular speech, singing, and real-time applications
5. **Customizability**: Allows fine-tuning for specific speakers or applications

For an exploration of all features and capabilities, refer to the rest of this wiki.

Sources: [README.md:8-12](), [README.md:38-45](), [README.md:50-136]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [hf_utils.py](hf_utils.py)
- [modules/commons.py](modules/commons.py)
- [requirements-mac.txt](requirements-mac.txt)
- [requirements.txt](requirements.txt)

</details>



This page guides you through the process of installing Seed-VC and setting up the necessary environment to run voice conversion tasks. Seed-VC supports zero-shot voice conversion, real-time voice conversion, and singing voice conversion capabilities without any training required. For information about using the system after installation, see [Voice Conversion Usage](#4).

## System Requirements

Before installing Seed-VC, ensure your system meets the following requirements:

- **Operating System**: Windows, macOS (with Apple Silicon support), or Linux
- **Python Version**: Python 3.10 recommended
- **GPU**: NVIDIA GPU recommended for optimal performance (especially for real-time voice conversion)
- **RAM**: Minimum 8GB, 16GB+ recommended
- **Storage**: At least 5GB for models and dependencies

## Installation Process

The installation process consists of setting up the Python environment and installing the required dependencies. The process varies slightly depending on your operating system.

```mermaid
flowchart TB
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C{"Operating System?"}
    C -->|"Windows/Linux"| D["Install from requirements.txt"]
    C -->|"Mac (Apple Silicon)"| E["Install from requirements-mac.txt"]
    D --> F["Optional: Install triton-windows for speedup"]
    E --> G["First Run (Auto-downloads models)"]
    F --> G
    G --> H["Installation Complete"]
```

Sources: [README.md:20-35]()

### Step 1: Clone the Repository

First, clone the Seed-VC repository to your local machine:

```bash
git clone https://github.com/Plachtaa/seed-vc.git
cd seed-vc
```

### Step 2: Install Dependencies

The installation command depends on your operating system:

#### Windows and Linux:

```bash
pip install -r requirements.txt
```

For Windows users, you can optionally install `triton-windows` to enable speedup for V2 models:

```bash
pip install triton-windows==3.2.0.post13
```

Sources: [README.md:22-35]()

#### Mac with Apple Silicon:

```bash
pip install -r requirements-mac.txt
```

Sources: [README.md:27-30](), [requirements-mac.txt:1-25]()

## Model Downloads

Seed-VC automatically downloads the necessary model checkpoints during the first run. This section explains how these models are downloaded and stored.

```mermaid
flowchart TB
    A["First Run of Inference/UI"] --> B["Check if Models Exist Locally"]
    B -->|"Not Found"| C["Download from HuggingFace"]
    C --> D["Store in ./checkpoints Directory"]
    B -->|"Found"| E["Load Existing Models"]
    D --> F["Ready to Use"]
    E --> F
```

Sources: [README.md:47-48](), [hf_utils.py:1-12]()

### Available Models

Seed-VC provides several pre-trained models for different purposes:

| Version | Model Name | Purpose | Sampling Rate | Content Encoder | Vocoder |
|---------|------------|---------|---------------|-----------------|---------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | 22050 | XLSR-large | HIFT |
| v1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | 22050 | Whisper-small | BigVGAN |
| v1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | 44100 | Whisper-small | BigVGAN |
| v2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | 22050 | ASTRAL-Quantization | BigVGAN |

Sources: [README.md:37-46]()

### Model Storage Location

When you first run any Seed-VC inference or UI script, the models are automatically downloaded and stored in the `./checkpoints` directory.

If you encounter issues accessing HuggingFace (e.g., in regions with network restrictions), you can use a mirror by adding the `HF_ENDPOINT` environment variable:

```bash
HF_ENDPOINT=https://hf-mirror.com python inference.py --source <source-wav> --target <reference-wav>
```

Sources: [README.md:47-48](), [hf_utils.py:5-12]()

## System Structure After Installation

After installation, your Seed-VC system will have the following directory structure:

```mermaid
graph TD
    A["seed-vc/"] --> B["checkpoints/"]
    A --> C["configs/"]
    A --> D["modules/"]
    A --> E["UI Scripts"]
    A --> F["Inference Scripts"]
    
    B --> G["Downloaded Models"]
    C --> H["Model Configurations"]
    D --> I["Core Components"]
    E --> J["app.py, app_vc.py, etc."]
    F --> K["inference.py, inference_v2.py"]
    
    subgraph "Model Downloads"
        G --> L["DiT_uvit_tat_xlsr_ema.pth"]
        G --> M["DiT_seed_v2_uvit_whisper_small_wavenet_bigvgan_pruned.pth"]
        G --> N["DiT_seed_v2_uvit_whisper_base_f0_44k_bigvgan_pruned_ft_ema.pth"]
        G --> O["v2/ (CFM and AR models)"]
    end
    
    subgraph "User Interfaces"
        J --> P["app.py (integrated UI)"]
        J --> Q["app_vc.py (voice conversion)"]
        J --> R["app_svc.py (singing voice conversion)"]
        J --> S["app_vc_v2.py (V2 model UI)"]
        J --> T["real-time-gui.py"]
    end
```

Sources: [README.md:96-134]()

## Verifying Installation

To verify that your installation is working correctly, you can run one of the provided interface scripts:

### Command Line Interface

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

Sources: [README.md:50-64]()

### Web User Interface

```bash
python app.py --enable-v1 --enable-v2
```

This will start the integrated web UI, allowing you to interact with Seed-VC through a browser interface at `http://localhost:7860/`.

Sources: [README.md:122-127]()

## Common Installation Issues and Solutions

### Missing Dependencies

If you encounter errors about missing packages, try reinstalling with the specific version:

```bash
pip install -r requirements.txt --force-reinstall
```

### HuggingFace Access Issues

For regions with limited access to HuggingFace, use:

```bash
HF_ENDPOINT=https://hf-mirror.com python <script>.py
```

Sources: [README.md:48]()

### Mac-specific Issue: _tkinter Module Not Found

On Mac, running `real-time-gui.py` might raise an error: `ModuleNotFoundError: No module named '_tkinter'`. This requires installing Python with Tkinter support.

Sources: [README.md:246-247]()

## Next Steps

After completing the installation and setup, you can:

1. For basic voice conversion usage, see [Regular Voice Conversion](#4.1)
2. For singing voice conversion, see [Singing Voice Conversion](#4.2)
3. For real-time voice conversion, see [Real-time Voice Conversion](#3.3)
4. For advanced parameters and fine-tuning options, see [Advanced Usage and Parameters](#4.3)

## System Architecture Overview

The following diagram provides a high-level overview of the components you've just installed and their relationships:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLIs["Command Line Interfaces"]
        CLIs --> InferenceV1["inference.py (V1)"]
        CLIs --> InferenceV2["inference_v2.py (V2)"]
        
        WebUIs["Web User Interfaces"]
        WebUIs --> AppVC["app_vc.py (VC)"]
        WebUIs --> AppSVC["app_svc.py (SVC)"]
        WebUIs --> AppVCV2["app_vc_v2.py (V2)"]
        WebUIs --> AppInt["app.py (Integrated)"]
        
        RTConverter["Real-Time Interface"]
        RTConverter --> RT["real-time-gui.py"]
    end
    
    subgraph "Model Components"
        V1Models["V1 Models"]
        V1Models --> XLSRTiny["seed-uvit-tat-xlsr-tiny (Real-time)"]
        V1Models --> WhisperSmall["seed-uvit-whisper-small-wavenet (VC)"]
        V1Models --> WhisperBase["seed-uvit-whisper-base (SVC)"]
        
        V2Models["V2 Models"]
        V2Models --> CFMAR["hubert-bsqvae-small (CFM+AR)"]
    end
    
    subgraph "Automatic Downloads"
        HFDownload["HuggingFace Download"]
        HFDownload --> CheckpointsDir["./checkpoints/ Directory"]
    end
    
    InferenceV1 --> V1Models
    InferenceV2 --> V2Models
    AppVC --> V1Models
    AppSVC --> WhisperBase
    AppVCV2 --> V2Models
    AppInt --> V1Models
    AppInt --> V2Models
    RT --> XLSRTiny
    
    V1Models --> HFDownload
    V2Models --> HFDownload
```

Sources: [README.md:37-46](), [README.md:96-134](), [hf_utils.py:5-12]()

For more detailed information about the system architecture, see [System Architecture Overview](#1.2).

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Seed-VC system architecture, detailing the main components and their interactions. It covers the structural organization of the voice conversion systems (V1 and V2), the processing pipelines, and how the different user interfaces connect to the core functionality. For detailed information about specific model architectures, see [V1 Model Architecture](#2.1) and [V2 Model Architecture](#2.2).

## High-Level System Overview

Seed-VC is built around a modular architecture with two main voice conversion systems (V1 and V2), multiple user interfaces, and shared infrastructure components.

```mermaid
graph TD
    subgraph "Core Voice Conversion Systems"
        ModelV1["V1 Model System (DiT-based)"]
        ModelV1 --> DiT["Diffusion Transformer"]
        ModelV1 --> ContentEncoders["Content Encoders"]
        ContentEncoders --> XLSR["XLSR-large"]
        ContentEncoders --> Whisper["Whisper-small/base"]
        
        ModelV2["V2 Model System (CFM/AR-based)"]
        ModelV2 --> CFM["Conditional Flow Matching"]
        ModelV2 --> AR["Autoregressive Model"]
        ModelV2 --> ASTRAL["ASTRAL-Quantization"]
    end
    
    subgraph "Shared Components"
        Vocoders["Vocoders"]
        Vocoders --> HIFT["HIFT"]
        Vocoders --> BigVGAN["BigVGAN"]
        Vocoders --> HiFiGAN["HiFiGAN"]
        
        FeatureExtractors["Feature Extractors"]
        FeatureExtractors --> RMVPE["RMVPE (F0 Extraction)"]
        FeatureExtractors --> CAMPPlus["CAMPPlus (Style Extraction)"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Interfaces"]
        WebUI["Web User Interfaces"]
        RealtimeUI["Real-Time Interface"]
    end
    
    ModelV1 <--> Vocoders
    ModelV1 <--> FeatureExtractors
    
    ModelV2 <--> Vocoders
    ModelV2 <--> FeatureExtractors
    
    CLI --> ModelV1
    CLI --> ModelV2
    
    WebUI --> ModelV1
    WebUI --> ModelV2
    
    RealtimeUI --> ModelV1
```

Sources: [README.md:38-45](), [app.py:46-98]()

## Voice Conversion Models

Seed-VC includes two different model architectures:

| Version | Primary Model Types | Content Encoder | Vocoder | Use Case |
|---------|---------------------|-----------------|---------|----------|
| V1 | Diffusion Transformer (DiT) | XLSR-large or Whisper | HIFT, BigVGAN, HiFiGAN | Voice and singing voice conversion |
| V2 | Conditional Flow Matching (CFM) + Autoregressive (AR) | ASTRAL-Quantization | BigVGAN | Voice and accent conversion |

Sources: [README.md:38-45]()

## Voice Conversion Pipeline

The general voice conversion pipeline follows a consistent pattern across both model versions:

```mermaid
flowchart LR
    subgraph "Input Processing"
        SourceAudio["Source Audio"] --> Resampling["Resampling"]
        ReferenceAudio["Reference Audio"] --> Resampling
    end
    
    subgraph "Feature Extraction"
        Resampling --> ContentExtraction["Content Extraction"]
        Resampling --> StyleExtraction["Style Extraction"]
        Resampling --> F0Extraction["F0 Extraction (Optional)"]
        
        ContentExtraction --> LengthRegulation["Length Regulation"]
    end
    
    subgraph "Voice Conversion"
        LengthRegulation --> DiffusionModel["Diffusion Model"]
        StyleExtraction --> DiffusionModel
        F0Extraction --> DiffusionModel
    end
    
    subgraph "Audio Generation"
        DiffusionModel --> Vocoder["Vocoder"]
        Vocoder --> OutputAudio["Output Audio"]
    end
```

Sources: [inference.py:257-408](), [README.md:38-45]()

## Model Loading and Inference Flow

The model loading process in Seed-VC follows a consistent pattern across different interfaces:

```mermaid
sequenceDiagram
    participant User
    participant Interface as Interface (CLI/Web/Real-time)
    participant ModelLoader as load_models()
    participant VCEngine as Voice Conversion Engine
    
    User->>Interface: Input source & reference audio
    Interface->>ModelLoader: Request model loading
    
    ModelLoader->>ModelLoader: Load model checkpoint
    ModelLoader->>ModelLoader: Load speech tokenizer (XLSR/Whisper/ASTRAL)
    ModelLoader->>ModelLoader: Load feature extractors (RMVPE/CAMPPlus)
    ModelLoader->>ModelLoader: Load vocoder (HIFT/BigVGAN/HiFiGAN)
    
    ModelLoader-->>Interface: Return loaded models
    
    Interface->>VCEngine: Process audio with loaded models
    
    VCEngine->>VCEngine: Extract content features
    VCEngine->>VCEngine: Extract style features
    VCEngine->>VCEngine: Extract F0 features (optional)
    VCEngine->>VCEngine: Length regulation
    VCEngine->>VCEngine: Apply diffusion model
    VCEngine->>VCEngine: Generate audio with vocoder
    
    VCEngine-->>Interface: Return converted audio
    Interface-->>User: Present converted audio
```

Sources: [inference.py:37-241](), [app.py:47-98]()

## Interface Architecture

Seed-VC provides multiple interfaces to access its voice conversion capabilities:

```mermaid
graph TD
    subgraph "User Interfaces"
        CLI["Command Line Interfaces"]
        CLI --> InferenceV1["inference.py (V1)"]
        CLI --> InferenceV2["inference_v2.py (V2)"]
        
        WebUI["Web User Interfaces"]
        WebUI --> AppVC["app_vc.py (Regular VC)"]
        WebUI --> AppSVC["app_svc.py (Singing VC)"]
        WebUI --> AppVCV2["app_vc_v2.py (V2 VC)"]
        WebUI --> Integrated["app.py (Integrated UI)"]
        
        RT["Real-Time Interface"]
        RT --> RealTimeGUI["real-time-gui.py"]
    end
    
    subgraph "Shared Interface Components"
        LoadModels["load_models()"]
        ConvertVoice["voice_conversion() / convert_voice()"]
    end
    
    InferenceV1 --> LoadModels
    InferenceV2 --> LoadModels
    AppVC --> LoadModels
    AppSVC --> LoadModels
    AppVCV2 --> LoadModels
    Integrated --> LoadModels
    RealTimeGUI --> LoadModels
    
    LoadModels --> ConvertVoice
    
    Integrated --> AppVC
    Integrated --> AppVCV2
```

Sources: [README.md:98-157](), [app.py:101-249]()

### Integrated Web UI

The integrated web UI (`app.py`) provides access to both V1 and V2 models through a tabbed interface:

```mermaid
graph TD
    subgraph "app.py Flow"
        CLIArgs["Parse CLI Arguments"] --> EnableCheck["Check enabled models"]
        EnableCheck --> LoadModels["Load enabled models"]
        LoadModels --> CreateUI["Create Gradio UI"]
        
        CreateUI --> V1Interface["create_v1_interface()"]
        CreateUI --> V2Interface["create_v2_interface()"]
        
        V1Interface --> GradioTabs["Add to Gradio Tabs"]
        V2Interface --> GradioTabs
        
        GradioTabs --> LaunchUI["Launch UI"]
    end
    
    subgraph "Model Wrappers"
        V1Interface --> SeedVCWrapper["SeedVCWrapper"]
        V2Interface --> V2Wrapper["V2 VC Wrapper"]
        
        SeedVCWrapper --> convert_voice_v1["convert_voice()"]
        V2Wrapper --> convert_voice_v2["convert_voice_with_streaming()"]
    end
```

Sources: [app.py:210-250]()

## Real-Time Voice Conversion System

The real-time voice conversion system provides low-latency processing for applications like online meetings and live streaming:

```mermaid
flowchart LR
    subgraph "Audio I/O System"
        InputDevice["Input Device (Microphone)"] --> AudioBuffer["Audio Buffer"]
        AudioBuffer --> VAD["Voice Activity Detection"]
        VAD --> Chunking["Audio Chunking"]
    end
    
    subgraph "Processing Pipeline"
        Chunking --> ExtraContext["Context Extension"]
        ExtraContext --> VCEngine["VC Engine (Tiny Model)"]
        VCEngine --> Crossfade["Crossfade Mechanism"]
    end
    
    subgraph "Output System"
        Crossfade --> OutputDevice["Output Device (Speaker)"]
    end
    
    subgraph "Parameters"
        DiffSteps["Diffusion Steps (4-10)"]
        BlockTime["Block Time (0.18s)"]
        CrossfadeLen["Crossfade Length (0.04s)"]
        ContextSize["Extra Context (2.5s left, 0.02s right)"]
        
        DiffSteps --> VCEngine
        BlockTime --> Chunking
        CrossfadeLen --> Crossfade
        ContextSize --> ExtraContext
    end
```

Sources: [README.md:129-156]()

## Integration Points Between Components

The voice conversion models integrate with various components through well-defined interfaces:

1. **Content Encoders** (XLSR, Whisper, ASTRAL): Extract semantic content from audio
2. **Style Extractors** (CAMPPlus): Extract voice characteristics from reference audio
3. **F0 Extractors** (RMVPE): Extract pitch information for singing or pitch-sensitive conversion
4. **Vocoders** (HIFT, BigVGAN, HiFiGAN): Convert model output into audio waveforms

Each model has specific integration requirements with these components, as shown in the following diagram:

```mermaid
graph TD
    subgraph "V1 Integration Points"
        V1["V1 Model Core"] --> V1Content["Content Encoder Interface"]
        V1Content --> XLSR["XLSR (real-time VC)"]
        V1Content --> Whisper["Whisper (offline/singing VC)"]
        
        V1["V1 Model Core"] --> V1Style["Style Encoder Interface"]
        V1Style --> CAMPPlus1["CAMPPlus"]
        
        V1["V1 Model Core"] --> V1F0["F0 Interface"]
        V1F0 --> RMVPE1["RMVPE"]
        
        V1["V1 Model Core"] --> V1Vocoder["Vocoder Interface"]
        V1Vocoder --> HIFT["HIFT (real-time)"]
        V1Vocoder --> BigVGAN1["BigVGAN (high-quality)"]
        V1Vocoder --> HiFiGAN["HiFiGAN (alternative)"]
    end
    
    subgraph "V2 Integration Points"
        V2["V2 Model Core"] --> V2Content["Speech Tokenizer Interface"]
        V2Content --> ASTRAL["ASTRAL-Quantization"]
        
        V2["V2 Model Core"] --> V2Style["Style Encoder Interface"]
        V2Style --> CAMPPlus2["CAMPPlus"]
        
        V2["V2 Model Core"] --> V2F0["F0 Interface"]
        V2F0 --> RMVPE2["RMVPE"]
        
        V2["V2 Model Core"] --> V2Vocoder["Vocoder Interface"]
        V2Vocoder --> BigVGAN2["BigVGAN"]
    end
```

Sources: [inference.py:37-241](), [README.md:38-45]()

## Model Configurability and Parameters

Both model versions offer parameters that can be configured at inference time:

| Parameter | V1 | V2 | Description |
|-----------|----|----|-------------|
| Diffusion Steps | ✓ | ✓ | Number of diffusion steps (higher for better quality) |
| Length Adjust | ✓ | ✓ | Adjust output speech rate |
| Inference CFG Rate | ✓ | - | Controls generation process in V1 |
| Intelligibility CFG Rate | - | ✓ | Controls pronunciation clarity in V2 |
| Similarity CFG Rate | - | ✓ | Controls voice similarity in V2 |
| F0 Condition | ✓ | - | Enable pitch conditioning (required for singing) |
| Auto F0 Adjust | ✓ | - | Automatically adjust pitch to match target |
| Pitch Shift | ✓ | - | Shift output pitch by semitones |
| Convert Style | - | ✓ | Enable accent/emotion conversion using AR model |
| Anonymization Only | - | ✓ | Convert to average voice without reference |

Sources: [README.md:51-95](), [app.py:110-138](), [app.py:167-186]()

## Conclusion

The Seed-VC architecture provides a flexible and modular approach to voice conversion, with two distinct model families (V1 and V2) serving different use cases. The system's components are designed to be interchangeable, allowing for various configurations to optimize for different scenarios like real-time conversion, high-quality offline conversion, or singing voice conversion. The multiple interfaces (CLI, Web UI, and real-time GUI) provide accessible ways to utilize the system's capabilities.

Sources: [README.md:1-18](), [README.md:38-45]()

---

# Page: Voice Conversion Models

# Voice Conversion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [modules/audio.py](modules/audio.py)
- [modules/diffusion_transformer.py](modules/diffusion_transformer.py)
- [modules/flow_matching.py](modules/flow_matching.py)
- [modules/length_regulator.py](modules/length_regulator.py)

</details>



This page describes the voice conversion models available in the Seed-VC repository. These models transform speech from a source speaker to match the voice characteristics of a target speaker while preserving the linguistic content of the original speech.

For information about using these models through the provided interfaces, see [User Interfaces](#3). For details about specific model architectures, see [V1 Model Architecture](#2.1) and [V2 Model Architecture](#2.2).

## Overview

Seed-VC provides two main generations of voice conversion models:

1. **V1 Models**: Based on Diffusion Transformer (DiT) architecture
2. **V2 Models**: Based on Conditional Flow Matching (CFM) and Autoregressive (AR) architecture

The models differ in their architecture, capabilities, and use cases:

| Version | Name | Purpose | Sampling Rate | Content Encoder | Vocoder | Hidden Dim | N Layers | Parameters | Remarks |
|---------|------|---------|---------------|-----------------|---------|------------|----------|------------|---------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | 22050 | XLSR-large | HIFT | 384 | 9 | 25M | Suitable for real-time voice conversion |
| v1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | 22050 | Whisper-small | BigVGAN | 512 | 13 | 98M | Suitable for offline voice conversion |
| v1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | 44100 | Whisper-small | BigVGAN | 768 | 17 | 200M | Strong zero-shot performance, singing voice conversion |
| v2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | 22050 | ASTRAL-Quantization | BigVGAN | 512 | 13 | 67M(CFM) + 90M(AR) | Best in suppressing source speaker traits |

Sources: [README.md:38-45]()

## Voice Conversion Pipeline

At a high level, all models in Seed-VC follow a similar voice conversion pipeline:

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> SemFn["Semantic Function<br/>(Whisper/XLSR/ASTRAL)"]
        Source --> F0Fn["F0 Function<br/>(RMVPE)"]
        Target --> StyleFn["Style Extraction<br/>(CAMPPlus)"]
    end
    
    subgraph "Voice Conversion"
        SemFn --> LengthReg["Length Regulation"]
        F0Fn --> |"Optional"| LengthReg
        LengthReg --> DiffModel["Diffusion Model<br/>(DiT/CFM)"]
        StyleFn --> DiffModel
    end
    
    subgraph "Audio Synthesis"
        DiffModel --> Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
        Vocoder --> Output["Output Audio"]
    end
```

The pipeline consists of the following steps:

1. **Content Extraction**: Extract linguistic content from the source audio using content encoders (XLSR, Whisper, or ASTRAL)
2. **F0 Extraction** (optional): Extract fundamental frequency (F0) for pitch information, particularly important for singing voice conversion
3. **Speaker Extraction**: Extract speaker characteristics from the reference audio using style encoders
4. **Length Regulation**: Adjust the timing of content features to match the desired output length
5. **Voice Conversion**: Transform the source content with the reference speaker characteristics using DiT (V1) or CFM (V2)
6. **Audio Synthesis**: Generate the converted audio using a vocoder (HIFT, BigVGAN, or HiFiGAN)

Sources: [README.md:51-76](), [README.md:80-95]()

## Model Comparison

The V1 and V2 models take fundamentally different approaches to voice conversion:

```mermaid
graph TD
    subgraph "V1 Model Pipeline"
        V1Source["Source Audio"] --> V1Content["Content Encoder<br/>(XLSR/Whisper)"]
        V1Target["Reference Audio"] --> V1Style["Style Encoder<br/>(CAMPPlus)"]
        V1Content --> V1DiT["Diffusion Transformer<br/>(DiT)"]
        V1Style --> V1DiT
        V1DiT --> V1Vocoder["Vocoder<br/>(HIFT/BigVGAN)"]
        V1Vocoder --> V1Output["Converted Audio"]
    end
    
    subgraph "V2 Model Pipeline"
        V2Source["Source Audio"] --> V2Content["Speech Tokenizer<br/>(ASTRAL)"]
        V2Target["Reference Audio"] --> V2Content
        V2Target --> V2Style["Style Extraction"]
        V2Content --> V2AR["AR Model<br/>(Optional for style/accent)"]
        V2Style --> V2AR
        V2AR --> V2CFM["Conditional Flow Matching<br/>(CFM)"]
        V2Style --> V2CFM
        V2CFM --> V2Vocoder["Vocoder<br/>(BigVGAN)"]
        V2Vocoder --> V2Output["Converted Audio"]
    end
```

Key differences include:
- **V1** uses continuous diffusion models with gradual denoising
- **V2** uses discrete tokenization and flow matching with optional autoregressive components
- **V1** focuses primarily on voice timbre conversion
- **V2** better handles accent/speaking style conversion

Sources: [README.md:40-45]()

## V1 Models: Key Components

The V1 models use a Diffusion Transformer (DiT) architecture implemented in [modules/diffusion_transformer.py:407-537]().

### DiT Architecture

```mermaid
graph TD
    subgraph "DiT Model Components"
        Input["Input Mel-spectrogram"] --> xEmbed["Feature Embedder<br/>x_embedder"]
        Time["Timestep t"] --> tEmbed["Timestep Embedder<br/>t_embedder"]
        Style["Style Vector"] --> sEmb["Style Conditioning"]
        Content["Content Features"] --> cEmb["Content Projection"]
        
        xEmbed --> Merge["cond_x_merge_linear"]
        tEmbed --> Trans["transformer"]
        sEmb --> Merge
        cEmb --> Merge
        
        Merge --> Trans
        Trans --> FinalMLP["final_mlp/wavenet"]
        FinalMLP --> Output["Output Mel-spectrogram"]
    end
```

The DiT components include:
- **Feature Embedders**: Transform input mel-spectrograms into representation space
- **Timestep Embedder**: Encodes the diffusion timestep 
- **Transformer Blocks**: Process the features with self-attention and feed-forward layers
- **Conditional Layer Norm**: Applies adaptive normalization based on timestep/style
- **Final Layer**: Produces the output mel-spectrogram (either MLP or WaveNet)

Sources: [modules/diffusion_transformer.py:407-482]()

### Diffusion Process Parameters

V1 models support the following key inference parameters:
- `diffusion-steps`: Controls denoising steps (higher = better quality, slower inference)
- `inference-cfg-rate`: Controls classifier-free guidance strength (default 0.7)
- `f0-condition`: For pitch-preserving conversion (mainly for singing)
- `auto-f0-adjust`: Adjusts source pitch to target pitch level
- `semi-tone-shift`: Shifts pitch by semitones for singing conversion

Sources: [README.md:54-77]()

## V2 Models: Key Components

The V2 model uses Conditional Flow Matching (CFM) implemented in [modules/flow_matching.py:159-167]() along with an optional autoregressive (AR) model.

### Conditional Flow Matching

```mermaid
graph TD
    subgraph "CFM Components"
        Input["Input Features"] --> DiT["DiT Estimator"]
        Time["Timestep t"] --> DiT
        Style["Style Vector"] --> DiT
        Content["Content Features"] --> DiT
        
        DiT --> ODE["ODE Solver<br/>solve_euler()"]
        ODE --> Output["Output Features"]
    end
```

V2 models support these key inference parameters:
- `intelligibility-cfg-rate`: Controls content clarity (0.0-1.0)
- `similarity-cfg-rate`: Controls similarity to reference voice (0.0-1.0) 
- `convert-style`: Whether to use AR model for accent conversion
- `anonymization-only`: Ignores reference audio for pure anonymization
- `top-p`, `temperature`, `repetition-penalty`: Controls AR model behavior

Sources: [README.md:81-93](), [modules/flow_matching.py:30-112]()

## Length Regulation

A critical component in both models is the length regulator implemented in [modules/length_regulator.py:28-141](). This adjusts content feature timing to match desired output length.

```mermaid
graph TD
    subgraph "InterpolateRegulator"
        Input["Input Features"] --> Embed["Feature Embedding"]
        Lengths["Target Lengths"] --> Interp["interpolate()"]
        
        Embed --> Interp
        Interp --> Model["model (Conv Layers)"]
        Model --> Output["Length-Adjusted Features"]
        
        F0["Optional F0"] --> F0Emb["f0_embedding"]
        F0Emb --> |"+"| Model
    end
```

The regulator supports:
- Both discrete and continuous inputs 
- Optional F0 conditioning (important for singing voice conversion)
- Feature interpolation for length adjustment
- Vector quantization (optional)

Sources: [modules/length_regulator.py:28-141]()

## Model Selection Guide

Choosing the right model depends on your specific use case:

| Model | Best For | Trade-offs |
|-------|----------|------------|
| V1 tiny (XLSR) | Real-time voice conversion | Lower quality, faster inference (~150ms per chunk) |
| V1 small (Whisper) | Offline voice conversion | Better quality, slower inference |
| V1 base (Whisper) | Singing voice conversion | High quality for singing, requires F0 conditioning |
| V2 | Voice & accent conversion | Best at anonymizing source, supports accent conversion |

Sources: [README.md:142](), [README.md:38-45]()

## Summary

Seed-VC provides multiple voice conversion models to suit different use cases:
- **V1 models** use Diffusion Transformers for high-quality voice conversion
- **V2 models** combine CFM with AR techniques for better voice and accent conversion
- Different variants are optimized for real-time, offline, and singing voice conversion

For information on using these models, see [User Interfaces](#3). For training details, see [Training and Fine-tuning](#5).

Sources: [README.md:161-217]()

---

# Page: V1 Model Architecture

# V1 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)
- [modules/diffusion_transformer.py](modules/diffusion_transformer.py)

</details>



This page provides a detailed explanation of the V1 model architecture of Seed-VC, the DiT-based (Diffusion Transformer) voice conversion system. The V1 model forms the foundation of Seed-VC's zero-shot voice conversion capabilities and is designed to convert speech from one voice to another while preserving linguistic content.

For information about the newer V2 model architecture, see [V2 Model Architecture](#2.2).

## Overview

The V1 model architecture follows a diffusion-based approach to voice conversion, using a Diffusion Transformer (DiT) as its core component. The model takes source speech and reference speech as inputs, extracts their content and style representations respectively, and generates a new speech that has the content of the source and the voice characteristics of the reference.

```mermaid
flowchart LR
    subgraph "Inputs"
        source["Source Audio"]
        reference["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        source --> contentEncoder["Content Encoder\n(XLSR/Whisper)"]
        source --> f0Extractor["F0 Extractor\n(RMVPE)"]
        reference --> styleEncoder["Style Encoder\n(CAMPPlus)"]
    end
    
    subgraph "Diffusion Process"
        contentEncoder --> lengthRegulator["Length Regulator"]
        f0Extractor -.-> |"Optional\n(for singing)"| lengthRegulator
        lengthRegulator --> DiT["Diffusion Transformer\n(DiT)"]
        styleEncoder --> DiT
    end
    
    subgraph "Audio Generation"
        DiT --> vocoder["Vocoder\n(HIFT/BigVGAN/HiFiGAN)"]
        vocoder --> output["Output Audio"]
    end
```

Sources: [README.md:38-46](), [inference.py:246-401]()

## Model Variants

The V1 architecture has three main variants, each optimized for different use cases:

| Model Name | Purpose | Sampling Rate | Content Encoder | Vocoder | Hidden Dim | Layers | Parameters |
|------------|---------|--------------|-----------------|---------|------------|--------|------------|
| seed-uvit-tat-xlsr-tiny | Real-time VC | 22050 Hz | XLSR-large | HIFT | 384 | 9 | 25M |
| seed-uvit-whisper-small-wavenet | Offline VC | 22050 Hz | Whisper-small | BigVGAN | 512 | 13 | 98M |
| seed-uvit-whisper-base | Singing VC | 44100 Hz | Whisper-base | BigVGAN | 768 | 17 | 200M |

Sources: [README.md:38-46]()

## Content Encoders

Content encoders extract linguistic information from the source speech, discarding speaker characteristics. The V1 model uses either XLSR or Whisper for content encoding.

### XLSR-large

The XLSR-based model (used in the tiny version) uses the XLSR-large speech model from Facebook AI to extract content representations:

```mermaid
flowchart LR
    audio["Audio Input"] --> resample["Resample to 16kHz"]
    resample --> feature["Wav2Vec2FeatureExtractor"]
    feature --> xlsrModel["Wav2Vec2Model\n(First N Layers Only)"]
    xlsrModel --> features["Content Features"]
```

The XLSR model processes audio at 16kHz and outputs hidden states representing linguistic content. The implementation truncates the model to use only the first few layers, which helps reduce computational requirements and enhances speaker-independent content representation.

Sources: [inference.py:186-215]()

### Whisper

The Whisper-based models (used in the larger variants) use OpenAI's Whisper model to extract content representations:

```mermaid
flowchart LR
    audio["Audio Input"] --> resample["Resample to 16kHz"]
    resample --> feature["WhisperFeatureExtractor"]
    feature --> masking["Input Feature Masking"]
    masking --> encoder["Whisper Encoder"]
    encoder --> features["Content Features"]
```

The Whisper encoder is particularly effective at capturing linguistic content while being robust to different speaker characteristics, making it well-suited for voice conversion tasks.

Sources: [inference.py:133-157]()

## Style Encoder

The style encoder extracts voice characteristics from the reference speech. All V1 model variants use CAMPPlus for style extraction.

```mermaid
flowchart LR
    audio["Reference Audio"] --> resample["Resample to 16kHz"]
    resample --> fbank["Kaldi FBANK\n(80 mel bins)"]
    fbank --> meanNorm["Mean Normalization"]
    meanNorm --> campplus["CAMPPlus Model"]
    campplus --> styleEmbedding["Style Embedding\n(192-dim)"]
```

CAMPPlus is a speaker verification model that produces fixed-dimension embeddings representing speaker characteristics. These embeddings help guide the diffusion process to generate speech with the target speaker's voice.

Sources: [inference.py:86-94](), [inference.py:318-323]()

## F0 Extraction (for Singing Voice Conversion)

For singing voice conversion, pitch information is crucial. The V1 model uses RMVPE (Robust Multiple-Voiced Pitch Estimator) for F0 extraction:

```mermaid
flowchart LR
    audio["Audio Input"] --> rmvpe["RMVPE Model"]
    rmvpe --> f0["F0 Contour"]
    f0 --> optional["Optional Pitch Shifting\n(Semi-tone Adjustment)"]
    optional --> adjustedF0["Adjusted F0 Contour"]
```

The F0 extraction is optional for regular speech conversion but essential for singing voice conversion to maintain the melody.

Sources: [inference.py:57-62](), [inference.py:325-351]()

## Length Regulation

The length regulator adjusts the content features to match the desired output length:

```mermaid
flowchart LR
    contentFeatures["Content Features"] --> lengthRegulator["Length Regulator"]
    targetLength["Target Length"] --> lengthRegulator
    f0contour["F0 Contour\n(Optional)"] -.-> lengthRegulator
    lengthRegulator --> adjustedFeatures["Length-Adjusted Features"]
```

Length regulation allows the model to control the speed of the output speech, useful for matching a specific timing or adjusting the speech rate.

Sources: [inference.py:354-360]()

## Diffusion Transformer (DiT) Architecture

The core of the V1 model is the Diffusion Transformer (DiT), which performs the actual voice conversion:

```mermaid
flowchart TD
    subgraph "DiT Architecture"
        direction TB
        input["Input Features"] --> embed["X Embedder"]
        
        embed --> transformer["Transformer Blocks"]
        
        subgraph "Transformer Block"
            direction TB
            tblock["Input"] --> attnNorm["Attention Norm"]
            attnNorm --> attention["Self-Attention"]
            attention --> attnOut["+ Input"]
            attnOut --> ffnNorm["FFN Norm"]
            ffnNorm --> ffn["Feed Forward Network"]
            ffn --> ffnOut["+ Attention Output"]
        end
        
        timeEmbed["Timestep Embedder"] --> transformer
        styleEmbed["Style Embedding"] --> transformer
        
        transformer --> finalLayer["Final Layer"]
        finalLayer --> output["Output Features"]
    end
```

The DiT architecture incorporates several unique features:

1. **Timestep Embedding**: Conditions the model on the diffusion timestep
2. **Style Embedding**: Conditions the model on the reference speaker's voice characteristics
3. **U-ViT Skip Connections**: Optional skip connections between transformer layers for better feature preservation
4. **Time as Token**: Optional feature to represent time as an additional token
5. **Final Layer Options**: Either MLP or WaveNet-based final processing

Sources: [modules/diffusion_transformer.py:407-537]()

### Transformer Block Details

```mermaid
flowchart LR
    subgraph "Transformer Block Details"
        direction LR
        input["Input"] --> attnNorm["AdaptiveLayerNorm"]
        timeCond["Time Condition"] --> attnNorm
        
        attnNorm --> attn["Multi-Head\nAttention"]
        attn --> skipConn1["+ Input"]
        
        skipConn1 --> ffnNorm["AdaptiveLayerNorm"]
        timeCond --> ffnNorm
        
        ffnNorm --> ffn["SiLU + Linear"]
        ffn --> output["Output\n(+ Skip Connection)"]
    end
```

Each transformer block integrates the time embedding through adaptive layer normalization, allowing fine-grained control over the diffusion process.

Sources: [modules/diffusion_transformer.py:150-191]()

## Diffusion Process

The diffusion process in the V1 model follows these steps:

```mermaid
flowchart TB
    contentFeatures["Content Features"] --> lengthReg["Length Regulation"]
    referenceFeatures["Reference Features"] --> styleEmbed["Style Embedding"]
    
    lengthReg --> diT["DiT Model"]
    styleEmbed --> diT
    timesteps["Diffusion Timesteps"] --> diT
    
    diT --> denoisedFeatures["Denoised Mel Spectrogram"]
    denoisedFeatures --> vocoder["Vocoder"]
    vocoder --> audioOutput["Audio Output"]
```

The process uses a fixed number of diffusion steps (typically 25-50 for high quality or 4-10 for real-time usage), with each step working to denoise the input based on the content and style conditions.

Sources: [inference.py:371-402]()

## Vocoder

The vocoder converts the generated mel spectrograms back into audio waveforms. The V1 model supports several vocoders:

### HIFT

Used in the tiny model for real-time applications, HIFT (HiFi-GAN with F0 Transform) provides efficient waveform generation with pitch control.

### BigVGAN

Used in the larger models, BigVGAN is a high-quality neural vocoder from NVIDIA that excels at generating natural speech, particularly for singing voice conversion with high-pitched voices.

### HiFiGAN

An alternative vocoder option that balances quality and efficiency.

Each vocoder is selected based on the specific requirements of the model variant, considering factors such as audio quality, computational efficiency, and specialized capabilities like singing voice reproduction.

Sources: [inference.py:96-130]()

## Voice Conversion Inference Pipeline

The complete voice conversion inference pipeline integrates all components:

```mermaid
flowchart TD
    sourceAudio["Source Audio"] --> resample1["Resample to Model SR"]
    referenceAudio["Reference Audio"] --> resample2["Resample to Model SR"]
    
    resample1 --> contentExtract["Content Extraction\n(XLSR/Whisper)"]
    resample1 -.-> f0Extract["F0 Extraction\n(Optional for Singing)"]
    resample2 --> styleExtract["Style Extraction\n(CAMPPlus)"]
    
    contentExtract --> lengthReg["Length Regulation"]
    f0Extract -.-> lengthReg
    
    lengthReg --> ditInference["DiT Inference"]
    styleExtract --> ditInference
    
    ditInference --> chunks["Process in Chunks\n(for Long Audio)"]
    chunks --> vocoder["Vocoder"]
    vocoder --> crossfade["Crossfade Chunks"]
    crossfade --> outputAudio["Output Audio"]
```

For long audio inputs, the pipeline processes the audio in chunks with overlapping sections, which are then crossfaded to create seamless output without artifacts.

Sources: [inference.py:256-408]()

## Configurations and Hyperparameters

The V1 model configuration is defined in YAML files, with different settings for each model variant. Key configurable parameters include:

- Sampling rate (22050 Hz or 44100 Hz)
- Hop length (256 or 512)
- Number of mel bins (typically 80)
- DiT model dimensions (hidden size, number of heads, number of layers)
- Diffusion steps (higher for better quality, lower for faster inference)
- Various conditioning options (F0, CFG rate, etc.)

These configurations allow the model to be adapted for different use cases, balancing quality, speed, and specific requirements like singing voice conversion.

Sources: [README.md:38-46](), [inference.py:63-67]()

## Model Loading and Initialization

The model loading process follows these steps:

```mermaid
flowchart TD
    start["Start Inference"] --> loadConfig["Load Configuration"]
    loadConfig --> buildModels["Build Model Components"]
    buildModels --> loadCheckpoints["Load Pretrained Weights"]
    loadCheckpoints --> setupEncoders["Setup Content Encoders"]
    setupEncoders --> setupVocoder["Setup Vocoder"]
    setupVocoder --> setupExtractors["Setup Feature Extractors"]
    setupExtractors --> modelReady["Model Ready for Inference"]
```

The system automatically downloads the appropriate checkpoints if not provided, making it easy to get started with the model.

Sources: [inference.py:37-241]()

This architecture enables Seed-VC's V1 model to perform high-quality zero-shot voice conversion with minimal reference audio (1-30 seconds) while maintaining content fidelity and achieving natural-sounding results.

---

# Page: V2 Model Architecture

# V2 Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [app_vc_v2.py](app_vc_v2.py)
- [configs/astral_quantization/default_2048.yml](configs/astral_quantization/default_2048.yml)
- [configs/astral_quantization/default_32.yml](configs/astral_quantization/default_32.yml)
- [configs/v2/vc_wrapper.yaml](configs/v2/vc_wrapper.yaml)
- [modules/audio.py](modules/audio.py)
- [modules/flow_matching.py](modules/flow_matching.py)
- [modules/length_regulator.py](modules/length_regulator.py)

</details>



This document provides a detailed technical overview of the V2 Model architecture in Seed-VC, a zero-shot voice conversion system. This architecture represents an evolution from the earlier [V1 Model Architecture](#2.1), with significant improvements in voice conversion capabilities, particularly in suppressing source speaker traits and enabling accent conversion. While both models support zero-shot voice conversion, the V2 model introduces additional capabilities for style/accent transfer and improved speaker anonymization.

## Overview

The V2 Model is a hybrid architecture that combines Conditional Flow Matching (CFM) with an optional Autoregressive (AR) model to achieve high-quality zero-shot voice and accent conversion. Unlike the V1 model which uses XLSR or Whisper as content encoder, V2 employs ASTRAL-Quantization for extracting discrete speech tokens, enabling better separation of content from speaker characteristics.

```mermaid
graph TD
    subgraph "V2 Model Architecture"
        Source["Source Audio"] --> ContentExtractor["ASTRAL-Quantization\n(Content Extractor)"]
        Reference["Reference Audio"] --> ContentExtractor
        Reference --> StyleEncoder["CAMPPlus\n(Style Encoder)"]
        
        ContentExtractor --> ARModel["AR Model\n(Optional)"]
        StyleEncoder --> ARModel
        
        ARModel --> CFM["Conditional Flow Matching\n(CFM)"]
        StyleEncoder --> CFM
        
        CFM --> Vocoder["BigVGAN\n(Vocoder)"]
        Vocoder --> Output["Converted Audio"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml](), [README.md:43-46]()

## Core Components

The V2 model consists of several interconnected components, each with specific roles in the voice conversion process:

### Content Extractor (ASTRAL-Quantization)

ASTRAL-Quantization serves as the content extractor in the V2 model, providing a speaker-disentangled tokenization of speech. It extracts two sets of discrete tokens:

1. **Narrow tokens** (codebook size: 32) - Capturing high-level linguistic content
2. **Wide tokens** (codebook size: 2048) - Capturing more detailed speech characteristics

```mermaid
flowchart LR
    subgraph "ASTRAL-Quantization"
        SSL["HuBERT SSL Model"] --> Encoder["ConvNeXtV2Stage\nEncoder"]
        Encoder --> split[["Feature Split"]]
        split --> NarrowQuantizer["Binary Spherical Quantizer\n(32 codebook size)"]
        split --> WideQuantizer["Binary Spherical Quantizer\n(2048 codebook size)"]
        
        NarrowQuantizer --> ARModel["AR Model Input"]
        WideQuantizer --> CFMModel["CFM Model Input"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml:65-101](), [configs/astral_quantization/default_32.yml](), [configs/astral_quantization/default_2048.yml]()

The ASTRAL-Quantization model:
- Uses Facebook's HuBERT as the underlying SSL (Self-Supervised Learning) model
- Applies ConvNeXtV2 encoder to process SSL features
- Employs Binary Spherical Quantization to create discrete tokens
- Outputs discrete tokens that capture linguistic content but are disentangled from speaker characteristics

### Autoregressive (AR) Model

The AR model is an optional component used for accent and style conversion. It processes the narrow tokens (codebook size: 32) from the content extractor and can generate new tokens influenced by the reference audio's style.

```mermaid
flowchart LR
    subgraph "AR Model (NaiveTransformer)"
        NarrowTokens["Content Tokens\n(Codebook Size: 32)"] --> LengthReg["InterpolateRegulator"]
        RefStyle["Reference Style\nEmbedding"] --> ARTransformer["NaiveTransformer\n(12 layers, 768 dim)"]
        LengthReg --> ARTransformer
        ARTransformer --> PredictedTokens["Predicted Tokens"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml:39-60]()

Key specifications:
- Based on a transformer architecture with 12 layers
- 768 hidden dimension with 12 attention heads
- Processes discrete tokens through a length regulator
- Can be disabled to perform only timbre conversion without style/accent transfer

### Conditional Flow Matching (CFM)

The CFM model is the core component responsible for generating the mel-spectrogram for voice conversion:

```mermaid
flowchart LR
    subgraph "Conditional Flow Matching"
        WideTokens["Content Tokens\n(Codebook Size: 2048)"] --> CFMLengthReg["InterpolateRegulator"]
        RefStyle["Reference Style\nEmbedding"] --> DiT["Diffusion Transformer\n(DiT)"]
        CFMLengthReg --> DiT
        RandomNoise["Random Noise"] --> DiT
        DiT --> MelSpec["Mel-Spectrogram"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml:15-38](), [modules/flow_matching.py]()

The CFM model:
- Uses a Diffusion Transformer (DiT) as the estimator
- Processes wide tokens from the content extractor through a length regulator
- Incorporates style embedding from the reference audio
- Supports classifier-free guidance during inference for controlling intelligibility and similarity

### Style Encoder (CAMPPlus)

The style encoder extracts speaker characteristics from the reference audio:

```mermaid
flowchart LR
    subgraph "Style Encoder (CAMPPlus)"
        RefAudio["Reference Audio"] --> MelExtract["Mel-Spectrogram\nExtraction"]
        MelExtract --> DTDNN["DTDNN Network"]
        DTDNN --> StyleEmbed["Style Embedding\n(192 dim)"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml:61-64]()

The CAMPPlus style encoder:
- Extracts mel-spectrograms from reference audio
- Processes them through a DTDNN (Dense Time-Delay Neural Network)
- Outputs a 192-dimensional style embedding representing speaker characteristics

### Vocoder (BigVGAN)

The vocoder converts the generated mel-spectrogram to waveform:

```mermaid
flowchart LR
    subgraph "Vocoder (BigVGAN)"
        MelSpec["Mel-Spectrogram"] --> BigVGAN["BigVGAN\n(22kHz, 80 mel bands)"]
        BigVGAN --> Waveform["Audio Waveform"]
    end
```

Sources: [configs/v2/vc_wrapper.yaml:102-105]()

## Voice Conversion Pipeline

The following diagram illustrates the complete pipeline of the V2 voice conversion process:

```mermaid
sequenceDiagram
    participant Source as Source Audio
    participant Reference as Reference Audio
    participant ASTRAL as ASTRAL-Quantization
    participant AR as AR Model
    participant CFM as CFM Model
    participant Vocoder as BigVGAN Vocoder
    
    Source->>ASTRAL: Extract content tokens
    Reference->>ASTRAL: Extract content tokens (for prompt)
    Reference->>+AR: Style information
    
    ASTRAL->>AR: Narrow tokens
    
    alt convert_style = true
        AR->>CFM: Generated tokens with reference style
    else convert_style = false
        ASTRAL->>CFM: Source content wide tokens
    end
    
    Reference->>CFM: Style embedding
    
    alt anonymization_only = true
        CFM->>Vocoder: Generated mel with average voice
    else anonymization_only = false
        CFM->>Vocoder: Generated mel with reference style
    end
    
    Vocoder->>-Source: Converted audio
```

Sources: [app_vc_v2.py:80-89](), [configs/v2/vc_wrapper.yaml]()

## Key Features and Capabilities

The V2 model architecture provides several advanced capabilities:

### 1. Style and Accent Conversion

V2 can transfer not just voice timbre but also speaking style and accent from the reference speaker. This is achieved through the AR model which can generate new tokens that reflect the reference speaker's pronunciation patterns.

### 2. Anonymization

The V2 model supports voice anonymization, where it can convert a source speaker's voice to an "average voice" without requiring a reference audio. This feature is particularly useful for privacy applications.

### 3. Multi-Parameter Control

The V2 model provides fine-grained control over various aspects of voice conversion:

| Parameter | Description | Range | Effect |
|-----------|-------------|-------|--------|
| Intelligibility CFG Rate | Controls clarity of linguistic content | 0.0-1.0 | Higher values preserve source speech content better |
| Similarity CFG Rate | Controls similarity to reference voice | 0.0-1.0 | Higher values make output sound more like reference |
| Top-p | Controls diversity of generated speech | 0.5-1.0 | Higher values allow more diverse outputs |
| Temperature | Controls randomness | 0.7-1.2 | Higher values increase randomness |
| Repetition Penalty | Penalizes repetition | 1.0-1.5 | Higher values reduce repetitive patterns |

Sources: [app_vc_v2.py:50-66](), [README.md:86-92]()

## Technical Specifications

| Aspect | Specification |
|--------|---------------|
| Model Size | 67M parameters (CFM) + 90M parameters (AR) |
| Sampling Rate | 22050 Hz |
| Mel-Spectrogram | 80 bands, hop size 256 |
| Content Token Types | Narrow (32) and Wide (2048) |
| Style Embedding Dimension | 192 |
| CFM Transformer | 13 layers, 512 hidden dimension, 8 heads |
| AR Transformer | 12 layers, 768 hidden dimension, 12 heads |
| Vocoder | BigVGAN (22kHz, 80 mel bands) |

Sources: [configs/v2/vc_wrapper.yaml](), [README.md:43-46]()

## Comparison with V1 Model

The V2 model represents a significant architectural advancement over the V1 model:

```mermaid
flowchart TB
    subgraph "V1 Model"
        V1Source["Source Audio"] --> V1Content["Content Encoder\n(XLSR/Whisper)"]
        V1Reference["Reference Audio"] --> V1Style["Style Encoder\n(CAMPPlus)"]
        V1Content --> V1DiT["Diffusion Transformer\n(DiT)"]
        V1Style --> V1DiT
        V1DiT --> V1Vocoder["Vocoder\n(HIFT/BigVGAN)"]
        V1Vocoder --> V1Output["Converted Audio"]
    end
    
    subgraph "V2 Model"
        V2Source["Source Audio"] --> V2Content["ASTRAL-Quantization\n(Discrete Tokens)"]
        V2Reference["Reference Audio"] --> V2Content
        V2Reference --> V2Style["Style Encoder\n(CAMPPlus)"]
        V2Content --> V2AR["AR Model\n(Optional)"]
        V2Style --> V2AR
        V2AR --> V2CFM["Conditional Flow Matching\n(CFM)"]
        V2Style --> V2CFM
        V2CFM --> V2Vocoder["Vocoder\n(BigVGAN)"]
        V2Vocoder --> V2Output["Converted Audio"]
    end
```

Sources: [README.md:38-46]()

Key differences:
1. **Content Representation**: V1 uses continuous representations from XLSR or Whisper, while V2 uses discrete tokens from ASTRAL-Quantization
2. **Generation Method**: V1 uses a standard Diffusion Transformer, while V2 uses a hybrid AR + CFM approach
3. **Capabilities**: V2 adds style/accent conversion and anonymization capabilities
4. **Speaker Disentanglement**: V2 is better at suppressing source speaker traits

## Implementation Details

The V2 model is implemented through several key classes:

### VoiceConversionWrapper

This class serves as the main entry point for the V2 model, coordinating the different components:

```mermaid
classDiagram
    class VoiceConversionWrapper {
        +content_extractor_narrow
        +content_extractor_wide
        +style_encoder
        +ar
        +cfm
        +vocoder
        +convert_voice()
        +convert_voice_with_streaming()
    }
    VoiceConversionWrapper --> CFM
    VoiceConversionWrapper --> "NaiveWrapper (AR)"
    VoiceConversionWrapper --> AstralQuantizer
    VoiceConversionWrapper --> CAMPPlus
    VoiceConversionWrapper --> BigVGAN
```

Sources: [configs/v2/vc_wrapper.yaml:1-3]()

### Length Regulator

The InterpolateRegulator class is used to adjust the length of features and handle discrete tokens:

```mermaid
classDiagram
    class InterpolateRegulator {
        +channels: int
        +sampling_ratios: Tuple
        +is_discrete: bool
        +codebook_size: int
        +forward(x, ylens, n_quantizers, f0)
    }
```

Sources: [modules/length_regulator.py:28-141](), [configs/v2/vc_wrapper.yaml:32-38](), [configs/v2/vc_wrapper.yaml:54-60]()

## Conclusion

The V2 model architecture represents a significant advancement in zero-shot voice conversion technology. By combining discrete speech tokens with a hybrid AR-CFM approach, it achieves superior source speaker trait suppression and enables new capabilities like style/accent conversion and anonymization. The modular design allows for flexible control over different aspects of the conversion process, making it adaptable to various use cases.

---

# Page: Vocoders

# Vocoders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [campplus_cn_common.bin](campplus_cn_common.bin)
- [configs/config.json](configs/config.json)
- [examples/reference/teio_0.wav](examples/reference/teio_0.wav)
- [examples/source/Wiz Khalifa,Charlie Puth - See You Again [vocals]_[cut_28sec].wav](examples/source/Wiz Khalifa,Charlie Puth - See You Again [vocals]_[cut_28sec].wav)
- [modules/bigvgan/alias_free_activation/cuda/activation1d.py](modules/bigvgan/alias_free_activation/cuda/activation1d.py)
- [modules/bigvgan/bigvgan.py](modules/bigvgan/bigvgan.py)
- [modules/hifigan/generator.py](modules/hifigan/generator.py)

</details>



## Introduction

Vocoders are essential components in the Seed-VC voice conversion system responsible for converting spectral representations (such as mel-spectrograms) into time-domain audio waveforms. After the voice conversion model transforms the content and style from source to target, vocoders synthesize the final audio output. This document describes the vocoder architectures supported in Seed-VC, how they integrate with the voice conversion pipeline, and their technical characteristics.

Sources: [modules/bigvgan/bigvgan.py:243-492](), [modules/hifigan/generator.py:282-454]()

## Supported Vocoders

Seed-VC supports three state-of-the-art neural vocoder architectures:

1. **BigVGAN** - An advanced GAN-based vocoder with anti-aliased periodic activations
2. **HiFiGAN** - A high-fidelity GAN-based vocoder with multi-period discriminators
3. **HIFT** - A hybrid approach combining Neural Source-Filter modeling with ISTFT-based synthesis

### Vocoder Architecture Comparison

```mermaid
flowchart TD
    subgraph "BigVGAN Architecture"
        bg_input["Mel-Spectrogram Input"] --> bg_pre["Pre-Conv"]
        bg_pre --> bg_up["Upsampling Layers"]
        bg_up --> bg_res["AMP Blocks<br>(Anti-aliased Multi-Periodicity)"]
        bg_res --> bg_post["Post-Conv + Activation"]
        bg_post --> bg_out["Waveform Output"]
    end
    
    subgraph "HiFiGAN Architecture"
        hg_input["Mel-Spectrogram Input"] --> hg_pre["Pre-Conv"]
        hg_pre --> hg_up["Upsampling Layers"]
        hg_up --> hg_res["ResBlocks<br>(Multi-Period Dilations)"]
        hg_res --> hg_post["Post-Conv"]
        hg_post --> hg_out["Waveform Output"]
    end
    
    subgraph "HIFT Architecture"
        hf_input["Mel-Spectrogram Input"] --> hf_pre["Pre-Conv"]
        hf_input --> hf_f0["F0 Extraction"]
        hf_f0 --> hf_source["Source Generation<br>(SourceModuleHnNSF)"]
        hf_source --> hf_stft["STFT"]
        hf_pre --> hf_up["Upsampling Layers"]
        hf_stft --> hf_fusion["Feature Fusion"]
        hf_up --> hf_fusion
        hf_fusion --> hf_res["ResBlocks"]
        hf_res --> hf_post["Post-Conv"]
        hf_post --> hf_istft["ISTFT"]
        hf_istft --> hf_out["Waveform Output"]
    end
```

Sources: [modules/bigvgan/bigvgan.py:243-386](), [modules/hifigan/generator.py:282-454]()

## BigVGAN

BigVGAN is an improved neural vocoder based on HiFi-GAN architecture that applies anti-aliased periodic activation functions for residual blocks.

### Key Features:

- Uses Snake or SnakeBeta activation functions with trainable parameters controlling periodicity
- Applies anti-aliasing via upsampling/downsampling in the activation functions
- Supports optimized CUDA kernels for faster inference
- Configured with multiple residual block types (AMPBlock1 or AMPBlock2)

### Internal Architecture

```mermaid
classDiagram
    class BigVGAN {
        +h: AttrDict
        +conv_pre: Conv1d
        +ups: ModuleList
        +resblocks: ModuleList
        +activation_post: Activation1d
        +conv_post: Conv1d
        +forward(x)
        +remove_weight_norm()
    }
    
    class AMPBlock1 {
        +convs1: ModuleList
        +convs2: ModuleList
        +activations: ModuleList
        +forward(x)
    }
    
    class AMPBlock2 {
        +convs: ModuleList
        +activations: ModuleList
        +forward(x)
    }
    
    class Activation1d {
        +upsample: UpSample1d
        +act: Snake|SnakeBeta
        +downsample: DownSample1d
        +forward(x)
    }
    
    BigVGAN --> AMPBlock1: contains
    BigVGAN --> AMPBlock2: contains
    AMPBlock1 --> Activation1d: uses
    AMPBlock2 --> Activation1d: uses
```

Sources: [modules/bigvgan/bigvgan.py:31-148](), [modules/bigvgan/bigvgan.py:150-240](), [modules/bigvgan/alias_free_activation/cuda/activation1d.py:35-77]()

## HiFiGAN and HIFT

HiFiGAN is a GAN-based vocoder model that uses a multi-period discriminator architecture. HIFT (HiFTNet) is an extension that combines Neural Source-Filter modeling with ISTFT-based synthesis.

### HiFT Architecture Details

HiFT leverages both neural networks and traditional signal processing techniques:

- Uses a harmonic source generator (`SourceModuleHnNSF`) to create a basic excitation signal
- Transforms the source signal via STFT for feature extraction
- Applies residual blocks with dilated convolutions for spectral shaping
- Performs ISTFT for final waveform synthesis
- Accepts F0 (fundamental frequency) as input for precise harmonic control

```mermaid
flowchart LR
    subgraph "HiFT Internal Components"
        direction TB
        input["Mel-Spectrograms"] --> conv_pre
        f0["F0 Input"] --> f0_upsamp["F0 Upsampling"]
        f0_upsamp --> m_source["SourceModuleHnNSF"]
        m_source --> source["Harmonic Source"]
        source --> stft["STFT Transform"]
        
        conv_pre --> upsampling["Upsampling Layers"]
        stft --> source_downs["Source Downsampling"]
        source_downs --> source_resblocks["Source ResBlocks"]
        
        upsampling --> fusion["Feature Fusion"]
        source_resblocks --> fusion
        
        fusion --> resblocks["ResBlocks"]
        resblocks --> conv_post["Post Convolution"]
        conv_post --> istft["ISTFT Synthesis"]
        istft --> output["Waveform Output"]
    end
```

Sources: [modules/hifigan/generator.py:282-454](), [modules/hifigan/generator.py:165-227](), [modules/hifigan/generator.py:230-279]()

## ResBlock Structure

Both vocoder architectures use residual blocks with dilated convolutions, but with different activation approaches:

```mermaid
flowchart LR
    subgraph "BigVGAN AMP Block"
        direction TB
        bg_input["Input"] --> bg_act1["Snake/SnakeBeta<br>Anti-aliased Activation"]
        bg_act1 --> bg_conv1["Dilated Conv"]
        bg_conv1 --> bg_act2["Snake/SnakeBeta<br>Anti-aliased Activation"]
        bg_act2 --> bg_conv2["Conv (Dilation=1)"]
        bg_conv2 --> bg_add(("+"))
        bg_input --> bg_add
        bg_add --> bg_output["Output"]
    end
    
    subgraph "HiFiGAN ResBlock"
        direction TB
        hg_input["Input"] --> hg_act1["Snake Activation"]
        hg_act1 --> hg_conv1["Dilated Conv"]
        hg_conv1 --> hg_act2["Snake Activation"]
        hg_act2 --> hg_conv2["Conv (Dilation=1)"]
        hg_conv2 --> hg_add(("+"))
        hg_input --> hg_add
        hg_add --> hg_output["Output"]
    end
```

Sources: [modules/bigvgan/bigvgan.py:31-148](), [modules/hifigan/generator.py:103-163]()

## Integration in Voice Conversion Pipeline

Vocoders serve as the final component in the voice conversion pipeline, converting intermediate representations to waveforms:

```mermaid
flowchart LR
    subgraph "Voice Conversion Pipeline"
        direction LR
        input["Source Audio"] --> features["Acoustic Feature<br>Extraction"]
        reference["Reference Audio"] --> style["Style Feature<br>Extraction"]
        
        features --> vc_model["Voice Conversion Model<br>(DiT/CFM)"]
        style --> vc_model
        
        vc_model --> mel["Converted<br>Mel-Spectrogram"]
        f0["F0 Information"] --> vocoder
        mel --> vocoder["Vocoder<br>(BigVGAN/HiFiGAN/HIFT)"]
        
        vocoder --> output["Converted Audio<br>Waveform"]
    end
```

Sources: [modules/bigvgan/bigvgan.py:360-386](), [modules/hifigan/generator.py:400-436]()

## Usage and Selection

Vocoders are used in Seed-VC in both inference and training modes. The system allows for selecting different vocoders based on quality and performance requirements.

### Model Loading and Selection

The vocoder models are loaded from pre-trained weights during inference. Selection is typically done through configuration settings. The choice depends on:

1. **Quality requirements** - BigVGAN typically offers higher quality but may be more computationally intensive
2. **Speed requirements** - HiFiGAN may be faster for real-time applications
3. **Specific use cases** - HIFT can be beneficial for precise pitch control in singing voice conversion

### Inference Parameters

When using vocoders for inference, several parameters can be configured:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `use_cuda_kernel` | Whether to use CUDA kernels in BigVGAN for faster inference | `False` |
| `use_tanh_at_final` | Apply tanh activation at the final layer | `True` |
| `audio_limit` | Value to clip generated audio to (-value, value) | `0.99` |
| `use_bias_at_final` | Whether to use bias at final convolution | `True` |

Sources: [modules/bigvgan/bigvgan.py:414-491](), [modules/hifigan/generator.py:452-454](), [configs/config.json:1-1]()

## Performance Considerations

Different vocoders offer trade-offs between quality and inference speed:

1. **BigVGAN**
   - Highest quality audio generation
   - Supports CUDA optimization for faster inference
   - Larger model size with more parameters

2. **HiFiGAN**
   - Good balance of quality and speed
   - Smaller model size
   - Widely compatible

3. **HIFT**
   - Specialized for precise pitch control
   - Good for singing voice conversion
   - Combines neural networks with signal processing

Sources: [modules/bigvgan/bigvgan.py:252-264](), [modules/hifigan/generator.py:283-305]()

## Summary

The vocoder component in Seed-VC is a crucial element that determines the final audio quality of the voice conversion system. By supporting multiple state-of-the-art vocoder architectures, Seed-VC allows for flexibility in balancing audio quality, computational requirements, and specific application needs. The integration of these vocoders with the voice conversion models creates a powerful end-to-end system for high-quality voice conversion.

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)

</details>



This page documents the various user interfaces available in the Seed-VC system. Seed-VC provides multiple ways to interact with its voice conversion capabilities, including command line interfaces, web-based user interfaces, and a real-time voice conversion application. Each interface is designed for different use cases and offers unique features while accessing the same underlying voice conversion technology.

For information about the voice conversion models themselves, see [Voice Conversion Models](#2). For details on performing specific voice conversion tasks, see [Voice Conversion Usage](#4).

## Interface Overview

Seed-VC provides three main types of interfaces:

1. **Command Line Interfaces (CLI)** - For batch processing and scripting
2. **Web User Interfaces (WebUI)** - For interactive use through a browser
3. **Real-Time Interface** - For low-latency voice conversion

The following diagram illustrates the relationship between these interfaces and the core voice conversion models:

```mermaid
flowchart TD
    subgraph "User Interfaces"
        direction TB
        CLI["Command Line Interfaces"]
        CLI --> InferenceV1["inference.py (V1)"]
        CLI --> InferenceV2["inference_v2.py (V2)"]
        
        WebUI["Web User Interfaces"]
        WebUI --> AppVC["app_vc.py (VC)"]
        WebUI --> AppSVC["app_svc.py (SVC)"]
        WebUI --> AppVCV2["app_vc_v2.py (V2)"]
        WebUI --> AppIntegrated["app.py (Integrated)"]
        
        RT["Real-Time Interface"]
        RT --> RealTimeGUI["real-time-gui.py"]
    end
    
    subgraph "Voice Conversion Models"
        V1["V1 Model\nDiT-based"]
        V2["V2 Model\nCFM/AR-based"]
    end
    
    V1 --- InferenceV1
    V1 --- AppVC
    V1 --- AppSVC
    V1 --- RealTimeGUI
    V1 --- AppIntegrated
    
    V2 --- InferenceV2
    V2 --- AppVCV2
    V2 --- AppIntegrated
```

Sources: [README.md:38-47](), [README.md:98-136]()

## Command Line Interfaces

Seed-VC provides command line interfaces for both V1 and V2 models, designed for batch processing and scripting use cases.

### inference.py (V1 Model)

The inference.py script is used for V1 model voice conversion from the command line. It supports both regular voice conversion and singing voice conversion.

Key parameters:
- `--source`: Path to the source audio file (required)
- `--target`: Path to the reference audio file (required)
- `--output`: Output directory for the converted audio (required)
- `--diffusion-steps`: Number of diffusion steps (default: 25, range: 4-50)
- `--length-adjust`: Speed adjustment factor (default: 1.0)
- `--inference-cfg-rate`: Controls output quality (default: 0.7)
- `--f0-condition`: Enable F0 input for singing voice conversion (default: False)
- `--auto-f0-adjust`: Automatically adjust pitch to match target (default: False)
- `--semi-tone-shift`: Pitch shift in semitones (default: 0)
- `--checkpoint`: Custom model checkpoint path (optional)
- `--config`: Custom model config path (optional)
- `--fp16`: Use float16 inference for faster processing (default: True)

Example usage:
```
python inference.py --source source.wav --target reference.wav --output ./output --diffusion-steps 25 --f0-condition True
```

Sources: [README.md:50-77]()

### inference_v2.py (V2 Model)

The inference_v2.py script is used for V2 model voice conversion, which supports voice and accent conversion.

Key parameters:
- `--source`: Path to the source audio file (required)
- `--target`: Path to the reference audio file (required)
- `--output`: Output directory for the converted audio (required)
- `--diffusion-steps`: Number of diffusion steps (default: 25)
- `--length-adjust`: Speed adjustment factor (default: 1.0)
- `--intelligibility-cfg-rate`: Controls pronunciation clarity (default: 0.7)
- `--similarity-cfg-rate`: Controls similarity to reference voice (default: 0.7)
- `--convert-style`: Enable accent & emotion conversion using AR model (default: true)
- `--anonymization-only`: Anonymize source speech without reference (default: false)
- `--top-p`: Controls AR model output diversity (default: 0.9)
- `--temperature`: Controls AR model randomness (default: 1.0)
- `--repetition-penalty`: Penalizes AR model repetition (default: 1.0)
- `--cfm-checkpoint-path`: Custom CFM model checkpoint path (optional)
- `--ar-checkpoint-path`: Custom AR model checkpoint path (optional)

Example usage:
```
python inference_v2.py --source source.wav --target reference.wav --output ./output --diffusion-steps 30 --convert-style true
```

Sources: [README.md:79-95]()

## Web User Interfaces

Seed-VC provides several web-based user interfaces built with Gradio, offering an intuitive way to interact with the voice conversion models through a browser.

```mermaid
flowchart TB
    subgraph "Web User Interfaces"
        AppVC["app_vc.py\nRegular Voice Conversion (V1)"]
        AppSVC["app_svc.py\nSinging Voice Conversion (V1)"]
        AppVCV2["app_vc_v2.py\nVoice & Style Conversion (V2)"]
        
        Integrated["app.py\nIntegrated Interface"]
        
        Integrated --> AppVC
        Integrated --> AppVCV2
    end
    
    subgraph "Function Calls"
        ConvertV1["convert_voice_v1_wrapper()"]
        ConvertV2["convert_voice_v2_wrapper()"]
        
        LoadV1["SeedVCWrapper()"]
        LoadV2["load_v2_models()"]
    end
    
    AppVC --> LoadV1
    AppSVC --> LoadV1
    AppVCV2 --> LoadV2
    
    Integrated --> ConvertV1
    Integrated --> ConvertV2
    
    ConvertV1 --> LoadV1
    ConvertV2 --> LoadV2
```

Sources: [README.md:98-127](), [app.py:47-98](), [app.py:209-250]()

### Regular Voice Conversion (app_vc.py)

The app_vc.py script provides a web interface for regular voice conversion using the V1 model.

```
python app_vc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

Parameters:
- `--checkpoint`: Optional path to a custom model checkpoint
- `--config`: Optional path to a custom model configuration
- `--fp16`: Enable float16 inference for faster processing (default: True)

The interface provides various controls similar to those available in the CLI version, including diffusion steps, length adjustment, and F0 conditioning options.

Sources: [README.md:98-105]()

### Singing Voice Conversion (app_svc.py)

The app_svc.py script provides a web interface specifically designed for singing voice conversion using the V1 model.

```
python app_svc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

Parameters are the same as app_vc.py, but the default model is optimized for singing voice conversion.

Sources: [README.md:107-112]()

### V2 Voice & Style Conversion (app_vc_v2.py)

The app_vc_v2.py script provides a web interface for voice and style conversion using the V2 model.

```
python app_vc_v2.py --cfm-checkpoint-path <path-to-cfm-checkpoint> --ar-checkpoint-path <path-to-ar-checkpoint> --compile
```

Parameters:
- `--cfm-checkpoint-path`: Optional path to a custom CFM model checkpoint
- `--ar-checkpoint-path`: Optional path to a custom AR model checkpoint
- `--compile`: Optional flag to enable torch.compile for performance optimization

Sources: [README.md:114-121]()

### Integrated Interface (app.py)

The app.py script provides an integrated web interface that can load both V1 and V2 models, allowing users to switch between them through a tabbed interface.

```
python app.py --enable-v1 --enable-v2 --compile
```

Parameters:
- `--enable-v1`: Enable the V1 model interface (Voice & Singing Voice Conversion)
- `--enable-v2`: Enable the V2 model interface (Voice & Style Conversion)
- `--compile`: Enable torch.compile for V2 model performance optimization

The integrated interface presents a tabbed UI when both V1 and V2 are enabled, with each tab providing the full functionality of the respective model interface.

```mermaid
sequenceDiagram
    title "Integrated Interface Startup Flow"
    participant User as "User"
    participant App as "app.py"
    participant V1 as "V1 Interface"
    participant V2 as "V2 Interface"
    participant Models as "Models"
    
    User->>App: Launch with --enable-v1 --enable-v2
    
    alt enable-v2 is true
        App->>Models: Load V2 models
        Models-->>App: V2 models loaded
        App->>V2: Create V2 interface
        V2-->>App: V2 interface created
    end
    
    alt enable-v1 is true
        App->>V1: Create V1 interface
        V1-->>App: V1 interface created
    end
    
    App->>User: Display tabbed interface
    
    User->>App: Select tab (V1 or V2)
    
    alt User selects V1
        App->>V1: Activate V1 interface
        User->>V1: Set parameters & submit
        V1->>Models: Process with V1 model
        Models-->>V1: Return results
        V1-->>User: Display results
    else User selects V2
        App->>V2: Activate V2 interface
        User->>V2: Set parameters & submit
        V2->>Models: Process with V2 model
        Models-->>V2: Return results
        V2-->>User: Display results
    end
```

Sources: [app.py:101-207](), [app.py:209-261]()

## Real-Time Interface

Seed-VC includes a real-time voice conversion GUI optimized for low-latency operation, making it suitable for online meetings, gaming, and live streaming.

```
python real-time-gui.py --checkpoint-path <path-to-checkpoint> --config-path <path-to-config>
```

Parameters:
- `--checkpoint-path`: Optional path to a custom model checkpoint
- `--config-path`: Optional path to a custom model configuration

The real-time interface uses the V1 model with the `seed-uvit-tat-xlsr-tiny` checkpoint by default, which is specifically optimized for real-time voice conversion.

```mermaid
flowchart LR
    subgraph "Real-Time Voice Conversion Pipeline"
        InputDevice["Input Device\n(Microphone)"]
        VAD["Voice Activity\nDetection"]
        Buffer["Audio Buffer"]
        Process["Chunked\nProcessing"]
        Crossfade["Crossfade\nMechanism"]
        OutputDevice["Output Device\n(Speaker)"]
        
        InputDevice --> VAD
        VAD --> Buffer
        Buffer --> Process
        Process --> Crossfade
        Crossfade --> OutputDevice
    end
    
    subgraph "GUI Parameters"
        DiffusionSteps["Diffusion Steps\n(4-10)"]
        CFGRate["Inference CFG Rate\n(0.0-0.7)"]
        MaxPrompt["Max Prompt Length\n(1.0-3.0s)"]
        BlockTime["Block Time\n(0.1-0.5s)"]
        CrossfadeLength["Crossfade Length\n(0.02-0.1s)"]
        ContextLeft["Extra Context (left)\n(0.5-3.0s)"]
        ContextRight["Extra Context (right)\n(0.0-0.1s)"]
    end
    
    DiffusionSteps --> Process
    CFGRate --> Process
    MaxPrompt --> Process
    BlockTime --> Buffer
    BlockTime --> Process
    CrossfadeLength --> Crossfade
    ContextLeft --> Process
    ContextRight --> Process
```

Key real-time parameters:
- **Diffusion Steps**: Number of diffusion steps (4-10 recommended for real-time)
- **Inference CFG Rate**: Controls quality vs. speed (0.7 default, 0.0 for 1.5x speedup)
- **Max Prompt Length**: Maximum reference audio length (affects inference speed)
- **Block Time**: Time length of each audio chunk (must exceed inference time)
- **Crossfade Length**: Overlap time between chunks for smooth transitions
- **Extra Context**: Additional history/future context for stability

The real-time interface achieves an algorithm delay of approximately:
`Block Time * 2 + Extra context (right)`

With typical settings, this results in around 430ms of algorithmic latency plus ~100ms of device-side delay.

Sources: [README.md:129-156]()

## Interface Implementation Details

### Common Interface Components

All Seed-VC interfaces share several common components and patterns:

1. **Model Loading**: All interfaces load the appropriate voice conversion models
2. **Parameter Handling**: Interfaces expose relevant parameters for their specific use case
3. **Audio Processing**: Conversion of input audio to the appropriate format
4. **Streaming Output**: Most interfaces support chunked processing for long inputs

The integrated app.py interface demonstrates how these components are coordinated:

```mermaid
classDiagram
    class AppIntegrated {
        +load_v2_models()
        +convert_voice_v1_wrapper()
        +convert_voice_v2_wrapper()
        +create_v1_interface()
        +create_v2_interface()
        +main()
    }
    
    class SeedVCWrapper {
        +convert_voice()
        +load_models()
    }
    
    class V2VCWrapper {
        +convert_voice_with_streaming()
        +load_checkpoints()
        +setup_ar_caches()
        +compile_ar()
    }
    
    AppIntegrated --> SeedVCWrapper : creates if V1 enabled
    AppIntegrated --> V2VCWrapper : creates if V2 enabled
```

Sources: [app.py:18-45](), [app.py:209-250]()

### Interface Parameter Comparison

The following table compares key parameters across the different interfaces:

| Parameter | CLI (V1) | CLI (V2) | WebUI (V1) | WebUI (V2) | Real-Time |
|-----------|----------|----------|------------|------------|-----------|
| Diffusion Steps | 4-50 | 4-50 | 1-200 | 1-200 | 4-10 |
| Length Adjust | 0.5-2.0 | 0.5-2.0 | 0.5-2.0 | 0.5-2.0 | N/A |
| F0 Condition | True/False | N/A | True/False | N/A | N/A |
| CFG Rate | 0.0-1.0 | N/A | 0.0-1.0 | N/A | 0.0-0.7 |
| Intelligibility CFG | N/A | 0.0-1.0 | N/A | 0.0-1.0 | N/A |
| Similarity CFG | N/A | 0.0-1.0 | N/A | 0.0-1.0 | N/A |
| Block Time | N/A | N/A | N/A | N/A | 0.1-0.5s |
| Crossfade Length | N/A | N/A | N/A | N/A | 0.02-0.1s |

Sources: [README.md:50-95](), [README.md:98-127](), [README.md:129-156](), [app.py:110-125](), [app.py:167-186]()

### Web Interface Implementation

The web interfaces are implemented using Gradio, a Python library for creating web interfaces for machine learning models. The integrated app.py interface demonstrates how multiple interfaces can be combined into a single application:

1. When started, app.py parses command line arguments to determine which models to load
2. It then creates the appropriate interfaces based on enabled models
3. If both V1 and V2 are enabled, it creates a tabbed interface
4. Each tab provides the full functionality of its respective model

The interface creation process is modular, with separate functions for creating V1 and V2 interfaces:
- `create_v1_interface()` in [app.py:101-149]()
- `create_v2_interface()` in [app.py:152-207]()

Sources: [app.py:101-207](), [app.py:209-250]()

## Usage Recommendations

Based on the different interfaces available, here are recommendations for common use cases:

| Use Case | Recommended Interface | Recommended Model | Notes |
|----------|----------------------|------------------|-------|
| Regular Voice Conversion | app_vc.py or inference.py | V1 (seed-uvit-whisper-small-wavenet) | Best for general voice conversion |
| Singing Voice Conversion | app_svc.py or inference.py | V1 (seed-uvit-whisper-base) | Set F0 condition to True |
| Voice & Accent Conversion | app_vc_v2.py or inference_v2.py | V2 (hubert-bsqvae-small) | Set convert-style to True |
| Real-time Conversion | real-time-gui.py | V1 (seed-uvit-tat-xlsr-tiny) | Optimize settings based on hardware |
| Batch Processing | inference.py or inference_v2.py | Depends on task | Best for scripting or automation |

Sources: [README.md:38-47](), [README.md:50-95](), [README.md:98-127](), [README.md:129-156]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [inference.py](inference.py)

</details>



This document provides a comprehensive guide to using Seed-VC's command line interface (CLI) for voice conversion tasks. The CLI tools allow users to perform voice conversion operations without a graphical interface, making them suitable for automation, batch processing, and server environments. For information about the web-based interface, see [Web User Interface](#3.2).

## Overview

Seed-VC provides two main command line interfaces:

1. `inference.py` - For using the V1 model architecture
2. `inference_v2.py` - For using the V2 model architecture

```mermaid
flowchart TD
    subgraph "Command Line Tools"
        inference["inference.py"]
        inference_v2["inference_v2.py"]
    end

    subgraph "Models"
        v1_models["V1 Models"]
        v1_models --> xlsr["XLSR-based"]
        v1_models --> whisper_small["Whisper-small"]
        v1_models --> whisper_base["Whisper-base (44kHz)"]
        
        v2_models["V2 Models"]
        v2_models --> astral["ASTRAL-Quantization"]
    end

    inference --> v1_models
    inference_v2 --> v2_models
```

Sources: [README.md:50-64](), [README.md:79-95]()

## V1 Command Line Interface (inference.py)

The V1 CLI uses a Diffusion Transformer (DiT) based architecture with various content encoders (XLSR or Whisper) for voice conversion.

### Basic Usage

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

### V1 CLI Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--source` | string | ./examples/source/source_s1.wav | Path to source speech file to be converted |
| `--target` | string | ./examples/reference/s1p1.wav | Path to reference speech file |
| `--output` | string | ./reconstructed | Output directory for converted audio |
| `--diffusion-steps` | int | 30 | Number of diffusion steps (30-50 for best quality, 4-10 for speed) |
| `--length-adjust` | float | 1.0 | Length adjustment factor (<1.0 speeds up, >1.0 slows down) |
| `--inference-cfg-rate` | float | 0.7 | Classifier-free guidance rate |
| `--f0-condition` | bool | False | Enable pitch condition (True for singing voice conversion) |
| `--auto-f0-adjust` | bool | False | Auto-adjust source pitch to target pitch level |
| `--semi-tone-shift` | int | 0 | Pitch shift in semitones (for singing voice conversion) |
| `--checkpoint` | string | None | Path to model checkpoint (auto-downloads if unspecified) |
| `--config` | string | None | Path to model config (auto-downloads if unspecified) |
| `--fp16` | bool | True | Enable half-precision inference |

Sources: [README.md:65-77](), [inference.py:410-424]()

### V1 Voice Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        source["Source Audio"]
        target["Reference Audio"]
        args["CLI Arguments"]
    end

    subgraph "Model Loading" 
        load_models["load_models()"]
        model["DiT Model"]
        semantic_fn["Speech Tokenizer"]
        f0_fn["F0 Extractor (optional)"]
        vocoder_fn["Vocoder"]
        campplus_model["CAMPPlus Model"]
    end

    subgraph "Feature Extraction"
        sem_features["Semantic Features"]
        f0_features["F0 Features (optional)"]
        style_features["Style Features"]
    end

    subgraph "Voice Conversion"
        length_reg["Length Regulation"]
        diffusion["Diffusion Process"]
    end

    subgraph "Output"
        generate["Waveform Generation"]
        save["Save Audio File"]
    end

    source --> load_models
    target --> load_models
    args --> load_models

    load_models --> model
    load_models --> semantic_fn
    load_models --> f0_fn
    load_models --> vocoder_fn
    load_models --> campplus_model

    source --> sem_features
    source --> f0_features
    target --> style_features

    semantic_fn --> sem_features
    f0_fn --> f0_features
    campplus_model --> style_features

    sem_features --> length_reg
    f0_features --> length_reg
    style_features --> diffusion
    length_reg --> diffusion

    diffusion --> generate
    vocoder_fn --> generate
    generate --> save
```

Sources: [inference.py:37-241](), [inference.py:256-408]()

## V2 Command Line Interface (inference_v2.py)

The V2 CLI uses a Conditional Flow Matching (CFM) architecture with an optional Autoregressive (AR) model for voice and accent conversion.

### Basic Usage

```bash
python inference_v2.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

### V2 CLI Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--source` | string | N/A | Path to source speech file to be converted |
| `--target` | string | N/A | Path to reference speech file |
| `--output` | string | N/A | Output directory for converted audio |
| `--diffusion-steps` | int | 25 | Number of diffusion steps |
| `--length-adjust` | float | 1.0 | Length adjustment factor (same as V1) |
| `--intelligibility-cfg-rate` | float | 0.7 | Control over linguistic content clarity (0.0-1.0) |
| `--similarity-cfg-rate` | float | 0.7 | Control over similarity to reference voice (0.0-1.0) |
| `--convert-style` | bool | true | Use AR model for accent & emotion conversion |
| `--anonymization-only` | bool | false | Anonymize source speech to "average voice" without reference |
| `--top-p` | float | 0.9 | Controls diversity of AR model output (0.5-1.0) |
| `--temperature` | float | 1.0 | Controls randomness of AR model output (0.7-1.2) |
| `--repetition-penalty` | float | 1.0 | Penalizes repetition in AR model output (1.0-1.5) |
| `--cfm-checkpoint-path` | string | None | Path to CFM model checkpoint |
| `--ar-checkpoint-path` | string | None | Path to AR model checkpoint |

Sources: [README.md:79-95]()

### V2 Voice Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        source["Source Audio"]
        target["Reference Audio"]
        args["CLI Arguments"]
    end

    subgraph "Model Loading"
        cfm_model["CFM Model"]
        ar_model["AR Model (optional)"]
        astral["ASTRAL Tokenizer"]
        bigvgan["BigVGAN Vocoder"]
    end

    subgraph "Feature Extraction"
        tokens["Speech Tokens"]
        style["Style Features"]
    end

    subgraph "Voice Conversion"
        ar_proc["AR Processing (optional)"]
        cfm_proc["CFM Processing"]
    end

    subgraph "Output"
        generate["Waveform Generation"]
        save["Save Audio File"]
    end

    source --> tokens
    target --> style
    args --> ar_proc
    args --> cfm_proc

    astral --> tokens
    tokens --> ar_proc
    style --> ar_proc
    ar_proc --> cfm_proc
    style --> cfm_proc
    cfm_proc --> generate
    bigvgan --> generate
    generate --> save
```

Sources: [README.md:79-95]()

## Common Use Cases

### Basic Voice Conversion

```bash
python inference.py --source input.wav --target reference.wav --output results --diffusion-steps 30
```

### Singing Voice Conversion

```bash
python inference.py --source input.wav --target reference.wav --output results --diffusion-steps 40 --f0-condition True
```

### Fast Voice Conversion (Lower Quality)

```bash
python inference.py --source input.wav --target reference.wav --output results --diffusion-steps 10
```

### V2 Voice and Accent Conversion

```bash
python inference_v2.py --source input.wav --target reference.wav --output results --convert-style true
```

### V2 Voice Conversion Only (No Accent/Style)

```bash
python inference_v2.py --source input.wav --target reference.wav --output results --convert-style false
```

Sources: [README.md:50-95]()

## Using Custom Checkpoints

Both CLI tools support using custom checkpoints for fine-tuned models:

```bash
python inference.py --source input.wav --target reference.wav --output results --checkpoint path/to/checkpoint.pth --config path/to/config.yml
```

```bash
python inference_v2.py --source input.wav --target reference.wav --output results --cfm-checkpoint-path path/to/cfm.pth --ar-checkpoint-path path/to/ar.pth
```

Sources: [README.md:50-95](), [inference.py:37-57]()

## Model Selection Guide

When choosing between V1 and V2 models through the CLI:

| Use Case | Recommended CLI | Model | Parameters |
|----------|-----------------|-------|------------|
| Regular voice conversion | inference.py | seed-uvit-whisper-small-wavenet | Default parameters |
| Real-time voice conversion | inference.py | seed-uvit-tat-xlsr-tiny | --diffusion-steps 10 |
| Singing voice conversion | inference.py | seed-uvit-whisper-base | --f0-condition True --diffusion-steps 40 |
| Voice & accent conversion | inference_v2.py | hubert-bsqvae-small | --convert-style true |
| Voice anonymization | inference_v2.py | hubert-bsqvae-small | --anonymization-only true |

Sources: [README.md:37-46](), [README.md:50-95]()

## Best Practices

1. **Model Selection**: Use V1 models for singing voice conversion and V2 models for accent/style conversion
2. **Diffusion Steps**: Higher values (30-50) for better quality, lower values (4-10) for faster inference
3. **Hardware Requirements**: GPU is recommended for reasonable inference speed
4. **Audio Input Quality**: Clean audio inputs without background noise yield the best results
5. **Custom Checkpoints**: Use fine-tuned models for specific speakers to improve similarity

Sources: [README.md:50-95](), [README.md:37-46]()

## Troubleshooting

- **Slow Inference**: Try reducing diffusion steps or using fp16 mode
- **Poor Voice Similarity**: Try using a longer reference audio (5-10 seconds of clean speech)
- **Out of Memory Errors**: Reduce batch size or use a model with fewer parameters
- **Network Access Issues**: Use `HF_ENDPOINT=https://hf-mirror.com` before commands if unable to access HuggingFace

Sources: [README.md:47-48]()

---

# Page: Web User Interface

# Web User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app.py](app.py)
- [app_svc.py](app_svc.py)
- [app_vc.py](app_vc.py)

</details>



This document describes the web-based user interfaces available in the Seed-VC repository for voice conversion. The web UIs provide an accessible way to use the voice conversion models without requiring command-line knowledge. For information about using the command-line interface, see [Command Line Interface](#3.1), and for real-time voice conversion, see [Real-time Voice Conversion](#3.3).

## Overview of Web Interfaces

Seed-VC provides several web interface options depending on your needs:

1. **Integrated UI (`app.py`)** - A combined interface that supports both V1 and V2 models
2. **Voice Conversion UI (`app_vc.py`)** - Specialized for regular voice conversion using the V1 model
3. **Singing Voice Conversion UI (`app_svc.py`)** - Optimized for singing voice conversion using the V1 model with F0 conditioning

```mermaid
flowchart TD
    subgraph "Web Interfaces"
        AppIntegrated["app.py<br/>Integrated UI"]
        AppVC["app_vc.py<br/>Voice Conversion UI"]
        AppSVC["app_svc.py<br/>Singing Voice Conversion UI"]
    end
    
    subgraph "Model Versions"
        V1["V1 Model<br/>(DiT-based)"]
        V2["V2 Model<br/>(CFM/AR-based)"]
    end
    
    AppIntegrated -- "supports" --> V1
    AppIntegrated -- "supports" --> V2
    AppVC -- "uses" --> V1
    AppSVC -- "uses" --> V1
```

Sources: [app.py:1-260](), [app_vc.py:1-16](), [app_svc.py:1-16]()

## Integrated Web UI (app.py)

The integrated web UI provides access to both V1 and V2 models through a tabbed interface. This is the recommended interface for most users as it provides all functionality in one place.

### Launching the Integrated UI

```bash
# Launch with both V1 and V2 models
python app.py --enable-v1 --enable-v2

# Launch with only V1 model
python app.py --enable-v1

# Launch with only V2 model
python app.py --enable-v2

# Optional: Use model compilation for speed (V2 only)
python app.py --enable-v2 --compile
```

### Interface Structure

```mermaid
graph TD
    subgraph "app.py"
        CLI["Command Line Arguments<br/>--enable-v1, --enable-v2, --compile"]
        
        subgraph "Model Loading"
            LoadV1["load_v1_models()"]
            LoadV2["load_v2_models()"]
        end
        
        subgraph "Interface Creation"
            CreateV1UI["create_v1_interface()"]
            CreateV2UI["create_v2_interface()"]
        end
        
        subgraph "Conversion Wrappers"
            V1Wrapper["convert_voice_v1_wrapper()"]
            V2Wrapper["convert_voice_v2_wrapper()"]
        end
        
        Main["main()"]
        GradioTabs["gr.Tabs()"]
        
        CLI --> Main
        Main --> LoadV1
        Main --> LoadV2
        Main --> CreateV1UI
        Main --> CreateV2UI
        CreateV1UI --> V1Wrapper
        CreateV2UI --> V2Wrapper
        V1Wrapper --> LoadV1
        V2Wrapper --> LoadV2
        CreateV1UI --> GradioTabs
        CreateV2UI --> GradioTabs
    end
```

Sources: [app.py:22-250]()

## Interface Features and Parameters

### V1 Model Interface (Voice & Singing Voice Conversion)

The V1 interface is designed for both regular voice conversion and singing voice conversion, with parameters optimized for these tasks.

```mermaid
flowchart LR
    subgraph "V1 Interface Parameters"
        SourceAudio["Source Audio<br/>Input"]
        ReferenceAudio["Reference Audio<br/>Input"]
        DiffusionSteps["Diffusion Steps<br/>(1-200, default: 10)"]
        LengthAdjust["Length Adjust<br/>(0.5-2.0, default: 1.0)"]
        CFGRate["Inference CFG Rate<br/>(0.0-1.0, default: 0.7)"]
        F0Condition["F0 Conditioned Model<br/>(checkbox)"]
        AutoF0["Auto F0 Adjust<br/>(checkbox)"]
        PitchShift["Pitch Shift<br/>(-24 to +24 semitones)"]
    end
    
    subgraph "V1 Outputs"
        StreamOutput["Stream Output<br/>(Real-time MP3)"]
        FullOutput["Full Output<br/>(High-quality WAV)"]
    end
    
    V1Process["convert_voice_v1_wrapper()"]
    
    SourceAudio --> V1Process
    ReferenceAudio --> V1Process
    DiffusionSteps --> V1Process
    LengthAdjust --> V1Process
    CFGRate --> V1Process
    F0Condition --> V1Process
    AutoF0 --> V1Process
    PitchShift --> V1Process
    
    V1Process --> StreamOutput
    V1Process --> FullOutput
```

Sources: [app.py:48-70](), [app.py:101-149]()

### V2 Model Interface (Voice & Style Conversion)

The V2 interface extends voice conversion capabilities with style, emotion, and accent conversion options.

```mermaid
flowchart LR
    subgraph "V2 Interface Parameters"
        SourceAudio["Source Audio<br/>Input"]
        ReferenceAudio["Reference Audio<br/>Input"]
        DiffusionSteps["Diffusion Steps<br/>(1-200, default: 30)"]
        LengthAdjust["Length Adjust<br/>(0.5-2.0, default: 1.0)"]
        IntelligibilityCFG["Intelligibility CFG Rate<br/>(0.0-1.0, default: 0.0)"]
        SimilarityCFG["Similarity CFG Rate<br/>(0.0-1.0, default: 0.7)"]
        TopP["Top-p<br/>(0.1-1.0, default: 0.9)"]
        Temperature["Temperature<br/>(0.1-2.0, default: 1.0)"]
        RepetitionPenalty["Repetition Penalty<br/>(1.0-3.0, default: 1.0)"]
        ConvertStyle["Convert Style/Emotion/Accent<br/>(checkbox)"]
        Anonymization["Anonymization Only<br/>(checkbox)"]
    end
    
    subgraph "V2 Outputs"
        StreamOutput["Stream Output<br/>(Real-time MP3)"]
        FullOutput["Full Output<br/>(High-quality WAV)"]
    end
    
    V2Process["convert_voice_v2_wrapper()"]
    
    SourceAudio --> V2Process
    ReferenceAudio --> V2Process
    DiffusionSteps --> V2Process
    LengthAdjust --> V2Process
    IntelligibilityCFG --> V2Process
    SimilarityCFG --> V2Process
    TopP --> V2Process
    Temperature --> V2Process
    RepetitionPenalty --> V2Process
    ConvertStyle --> V2Process
    Anonymization --> V2Process
    
    V2Process --> StreamOutput
    V2Process --> FullOutput
```

Sources: [app.py:73-98](), [app.py:152-205]()

## Voice Conversion Web Interface (app_vc.py)

The `app_vc.py` provides a standalone web interface specifically for regular voice conversion using the V1 model. This interface is simpler and focused solely on voice conversion.

### Features and Parameters

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| Source Audio | The audio to be converted | File upload | - |
| Reference Audio | The voice to convert to | File upload | - |
| Diffusion Steps | Controls quality vs. speed | 1-200 | 10 |
| Length Adjust | Controls playback speed | 0.5-2.0 | 1.0 |
| Inference CFG Rate | Controls guidance strength | 0.0-1.0 | 0.7 |

Sources: [app_vc.py:358-364]()

## Singing Voice Conversion Web Interface (app_svc.py)

The `app_svc.py` provides a specialized interface for singing voice conversion, which requires F0 (pitch) conditioning for effective results.

### Features and Parameters

| Parameter | Description | Range | Default |
|-----------|-------------|-------|---------|
| Source Audio | The audio to be converted | File upload | - |
| Reference Audio | The voice to convert to | File upload | - |
| Diffusion Steps | Controls quality vs. speed | 1-200 | 10 |
| Length Adjust | Controls playback speed | 0.5-2.0 | 1.0 |
| Inference CFG Rate | Controls guidance strength | 0.0-1.0 | 0.7 |
| Auto F0 Adjust | Automatically adjust pitch to target voice | Checkbox | Enabled |
| Pitch Shift | Manually shift pitch | -24 to +24 semitones | 0 |

Sources: [app_svc.py:403-411]()

## Voice Conversion Pipeline

All web interfaces follow a similar pipeline for processing audio and generating conversions:

```mermaid
flowchart TD
    subgraph "Input Processing"
        SourceAudio["Source Audio"] --> LoadSource["Load Source Audio"]
        ReferenceAudio["Reference Audio"] --> LoadRef["Load Reference Audio"]
        LoadSource --> Resample16k["Resample to 16kHz"]
        LoadRef --> ClipRef["Clip to 25 seconds"]
        ClipRef --> Resample16kRef["Resample to 16kHz"]
    end
    
    subgraph "Feature Extraction"
        Resample16k --> ExtractContent["Extract Content Features<br/>(semantic_fn)"]
        Resample16kRef --> ExtractRefContent["Extract Reference Features<br/>(semantic_fn)"]
        LoadSource --> GenerateMel["Generate Mel Spectrogram<br/>(to_mel)"]
        LoadRef --> GenerateRefMel["Generate Reference Mel<br/>(to_mel)"]
        Resample16kRef --> ExtractStyle["Extract Style Embedding<br/>(campplus_model)"]
        
        conditionalF0{{"F0 Conditioning?"}}
        Resample16k --> conditionalF0
        Resample16kRef --> conditionalF0
        conditionalF0 -- "Yes" --> ExtractF0["Extract F0<br/>(f0_fn)"]
        conditionalF0 -- "Yes" --> ExtractRefF0["Extract Reference F0<br/>(f0_fn)"]
        ExtractF0 --> AdjustF0["Adjust F0<br/>(optional)"]
    end
    
    subgraph "Voice Conversion"
        ExtractContent --> LengthReg["Length Regulation<br/>(length_regulator)"]
        ExtractRefContent --> LengthRegRef["Reference Length Regulation"]
        LengthReg --> ConcatCond["Concatenate Conditions"]
        LengthRegRef --> ConcatCond
        AdjustF0 --> LengthReg
        ExtractStyle --> InferenceModel["Diffusion Model Inference<br/>(cfm.inference)"]
        ConcatCond --> InferenceModel
        GenerateRefMel --> InferenceModel
    end
    
    subgraph "Audio Generation and Streaming"
        InferenceModel --> VocoderFn["Vocoder<br/>(vocoder_fn)"]
        VocoderFn --> StreamMP3["Stream MP3 Output"]
        VocoderFn --> SaveWAV["Generate WAV Output"]
    end
```

Sources: [app_vc.py:222-343](), [app_svc.py:241-388]()

## Using the Web Interface

1. **Launch the interface** with one of the commands mentioned above
2. **Access the web UI** through the provided URL (typically http://127.0.0.1:7860)
3. **Upload the source audio** you want to convert
4. **Upload the reference audio** containing the target voice
5. **Adjust parameters** as needed:
   - For higher quality, increase diffusion steps (50-100 for best quality)
   - For singing voice conversion, enable F0 conditioning
   - For pitch adjustments, use the pitch shift slider
   - For style/emotion conversion (V2), enable the convert style checkbox
6. **Click "Submit"** to start the conversion
7. **Listen to the streaming output** as it's generated
8. **Download the final WAV** file for the highest quality result

## Handling Long Audio

For audio files that exceed 30 seconds in total duration (source + reference), the system processes the source audio in chunks with these features:

1. **Automatic chunking** with 5-second overlap between chunks
2. **Crossfading** is applied to smooth transitions between chunks 
3. **Streaming output** to provide immediate feedback

The reference audio is always clipped to a maximum of 25 seconds.

Sources: [app_vc.py:234-256](), [app_svc.py:257-277](), [app_vc.py:206-210]()

## Performance Considerations

- **Diffusion steps**: More steps = higher quality but slower processing (10 steps for quick tests, 50-100 for high quality)
- **GPU acceleration** is recommended for reasonable processing speed
- **FP16 precision** is used by default to improve performance (can be disabled with `--fp16 False`)
- **Model compilation** can improve V2 model performance (use `--compile` option)

Source: [app.py:22-44](), [app_vc.py:386-388](), [app_svc.py:436-440]()

---

# Page: Real-time Voice Conversion

# Real-time Voice Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [real-time-gui.py](real-time-gui.py)

</details>



This document explains how to use Seed-VC's real-time voice conversion system, which allows for low-latency voice conversion suitable for online meetings, gaming, and live streaming. For information about offline voice conversion, see [Command Line Interface](#3.1) and [Web User Interface](#3.2).

## Overview

The real-time voice conversion system in Seed-VC processes audio in small chunks with minimal delay, transforming your voice into a target voice in near real-time. The system achieves this through optimized processing algorithms and efficient audio streaming, with a typical algorithm delay of approximately 300-430ms and device-side delay of around 100ms.

```mermaid
flowchart LR
    subgraph "Input"
        mic["Microphone Input"]
    end
    
    subgraph "Processing"
        vad["Voice Activity Detection"]
        chunk["Audio Chunking"]
        convert["Voice Conversion"]
        crossfade["Crossfade Mechanism"]
    end
    
    subgraph "Output"
        speaker["Speaker Output"]
    end
    
    mic --> vad
    vad --> chunk
    chunk --> convert
    convert --> crossfade
    crossfade --> speaker
```

Sources: [README.md:11-12](), [real-time-gui.py]()

## System Architecture

The real-time voice conversion system combines several components to achieve low-latency conversion while maintaining voice quality:

```mermaid
flowchart TD
    subgraph "Audio I/O"
        input["Input Device<br>(Microphone)"]
        output["Output Device<br>(Speaker)"]
    end
    
    subgraph "Processing Pipeline"
        vad["Voice Activity<br>Detection"]
        buffer["Audio Buffer"]
        semantic["Semantic<br>Function"]
        diffusion["Diffusion Model"]
        crossfade["Crossfade<br>Mechanism"]
    end
    
    subgraph "Reference Processing"
        ref["Reference Audio"]
        ref_content["Content Encoder"]
        ref_style["Style Encoder"]
    end
    
    input --> buffer
    buffer --> vad
    vad --> semantic
    semantic --> diffusion
    
    ref --> ref_content
    ref --> ref_style
    ref_content --> diffusion
    ref_style --> diffusion
    
    diffusion --> crossfade
    crossfade --> output
```

Sources: [real-time-gui.py:32-141](), [README.md:129-156]()

### Core Components

1. **Audio Stream Management**: Handles input/output audio device configuration and streaming
2. **Voice Activity Detection (VAD)**: Detects when the user is speaking to minimize processing silent segments
3. **Semantic Content Extraction**: Extracts linguistic content from input speech
4. **Style Embedding**: Maintains the reference voice's characteristics
5. **Diffusion Model Inference**: Converts input voice to target voice in real-time
6. **Crossfade Mechanism**: Ensures smooth transitions between audio chunks

### Processing Flow

The real-time system operates on a chunked processing model:

```mermaid
sequenceDiagram
    participant Audio as "Audio Input Stream"
    participant Buffer as "Audio Buffer"
    participant VAD as "Voice Activity Detection"
    participant Semantic as "Semantic Function"
    participant DM as "Diffusion Model"
    participant Output as "Audio Output Stream"
    
    Audio->>Buffer: Stream audio chunks
    Buffer->>VAD: Check for speech
    VAD->>Buffer: Skip if no speech detected
    Buffer->>Semantic: Extract content features
    Semantic->>DM: Pass content encoding
    Note over DM: Apply reference<br>voice style
    DM->>Output: Generate converted audio
    Note over Output: Apply crossfade with<br>previous chunk
```

Sources: [real-time-gui.py:952-1114]()

## Using the Real-time GUI

The real-time voice conversion is accessed through a dedicated GUI that provides controls for all conversion parameters.

### Launching the GUI

To start the real-time voice conversion GUI, run:

```
python real-time-gui.py [--checkpoint-path PATH] [--config-path PATH] [--fp16 True/False]
```

Where:
- `--checkpoint-path`: Path to a custom model checkpoint (optional)
- `--config-path`: Path to a custom model configuration (optional)
- `--fp16`: Whether to use half-precision floating point for inference (default: True)

Sources: [README.md:129-134](), [real-time-gui.py:1176-1190]()

### GUI Interface

The GUI provides several panels for configuring the voice conversion:

1. **Reference Audio Selection**: Load a voice sample to use as the target voice
2. **Sound Device Configuration**: Select input/output devices and sample rate options
3. **Performance Settings**: Adjust parameters affecting latency and quality
4. **Regular Settings**: Control diffusion steps and other model parameters

Sources: [real-time-gui.py:463-688]()

## Key Parameters and Settings

### Critical Performance Parameters

| Parameter | Description | Recommended Range | Effect |
|-----------|-------------|-------------------|--------|
| Block Time | Time length for each audio chunk | 0.04s - 0.5s | Lower values reduce latency but may decrease quality |
| Diffusion Steps | Number of diffusion inference steps | 4 - 10 | Lower values speed up inference but reduce quality |
| Crossfade Length | Length of crossfade between chunks | 0.02s - 0.1s | Smooths transitions between audio chunks |
| Extra Context Time (left) | Additional context for better continuity | 0.5s - 5.0s | Increases quality but adds processing overhead |
| Extra Context Time (right) | Future context for improved coherence | 0.02s - 0.5s | Adds latency but improves quality |

Sources: [README.md:138-143](), [real-time-gui.py:604-659]()

### Model Configuration

The system uses a specialized model optimized for real-time processing:

| Model | Content Encoder | Vocoder | Hidden Dim | Parameters | Sampling Rate |
|-------|----------------|---------|------------|------------|---------------|
| seed-uvit-tat-xlsr-tiny | XLSR-large | HIFT | 384 | 25M | 22050 Hz |

Sources: [README.md:40-42]()

## Performance Considerations

### Processing Pipeline Latency

The total conversion latency consists of:

1. **Algorithm delay**: Block Time * 2 + Extra context (right) ≈ 300-430ms
2. **Device side delay**: Hardware-dependent I/O latency ≈ 100ms
3. **Inference time**: Time to process each audio chunk (dependent on hardware)

For the reference configuration on an NVIDIA RTX 3060 Laptop GPU:

| Parameter | Value |
|-----------|-------|
| Diffusion Steps | 10 |
| Inference CFG Rate | 0.7 |
| Max Prompt Length | 3.0s |
| Block Time | 0.18s |
| Crossfade Length | 0.04s |
| Extra Context (left) | 2.5s |
| Extra Context (right) | 0.02s |
| Estimated Latency | 430ms |
| Inference Time per Chunk | 150ms |

Sources: [README.md:138-143](), [README.md:155-156]()

### Hardware Requirements

The real-time voice conversion system is computationally intensive and requires:

- A discrete GPU (strongly recommended)
- Adequate CPU for audio processing and VAD
- Low-latency audio devices

Note that inference speed may drop when running other GPU-intensive tasks simultaneously (e.g., gaming, video playback).

Sources: [README.md:136-137]()

## Advanced Usage

### Audio Routing

For applications like streaming or virtual meetings, you may want to route the converted audio to a virtual microphone:

1. Install a virtual audio cable solution like [VB-CABLE](https://vb-audio.com/Cable/)
2. Configure the GUI output device to use the virtual cable input
3. Configure your application to use the virtual cable output as its microphone source

Sources: [README.md:158-159]()

### Voice Activity Detection

The system uses a Voice Activity Detection (VAD) model to detect when you're speaking. This prevents processing silence or background noise and conserves computational resources. The VAD model optimizes performance by:

1. Only processing audio chunks that contain speech
2. Silencing output when no speech is detected
3. Maintaining consistent processing load

Sources: [real-time-gui.py:398-400](), [real-time-gui.py:973-981]()

## Troubleshooting

### Performance Issues

If experiencing high latency or poor audio quality:

1. Reduce diffusion steps (try 4-8)
2. Decrease block time
3. Reduce max prompt length
4. Set inference CFG rate to 0.0 for ~1.5x speedup
5. Ensure no other GPU-intensive applications are running
6. Check that inference time is less than block time

### Audio Artifacts

If experiencing audio glitches or artifacts:

1. Increase crossfade length
2. Increase extra context time
3. Use higher quality audio devices
4. Ensure clean reference audio

### Mac-Specific Issues

On Mac systems, the GUI might raise an error: `ModuleNotFoundError: No module named '_tkinter'`. In this case, Python needs to be installed with Tkinter support. Refer to the [Known Issues section in README](README.md:246-247)() for details.

Sources: [README.md:246-247]()

## Implementation Details

### Audio Processing Flow

The real-time conversion uses a sophisticated processing pipeline:

```mermaid
flowchart TD
    subgraph "Input Processing"
        audio["audio_callback()"]
        vad_model["VAD Model"]
        buffer["Input Buffer"]
    end
    
    subgraph "Feature Extraction"
        semantic_fn["semantic_fn()"]
        resampler["Resampler"]
    end
    
    subgraph "Model Inference"
        custom_infer["custom_infer()"]
        prompt_condition["prompt_condition"]
        length_regulator["length_regulator()"]
        diffusion["DiT Inference"]
    end
    
    subgraph "Output Processing"
        sola["SOLA Algorithm"]
        crossfade["Crossfade"]
        output_buffer["Output Buffer"]
    end
    
    audio --> vad_model
    vad_model -- "Speech Detected" --> buffer
    buffer --> resampler
    resampler --> semantic_fn
    
    semantic_fn --> length_regulator
    length_regulator --> diffusion
    prompt_condition --> diffusion
    
    diffusion --> sola
    sola --> crossfade
    crossfade --> output_buffer
    output_buffer --> audio
```

Sources: [real-time-gui.py:44-141](), [real-time-gui.py:952-1114]()

### Key Function Explanation

The `custom_infer()` function handles the core voice conversion process:

1. Uses cached reference voice features for efficiency
2. Processes the current audio chunk with semantic content extraction
3. Adjusts timing between content encoder and diffusion model
4. Concatenates prompt condition with current content
5. Runs diffusion model inference to generate converted speech
6. Applies vocoder to generate final audio waveform

Sources: [real-time-gui.py:44-141]()

The `audio_callback()` function manages real-time audio processing:

1. Receives audio input chunks from the sound device
2. Applies Voice Activity Detection to identify speech segments
3. Manages audio buffer sliding window
4. Calls voice conversion when speech is detected
5. Applies SOLA (Synchronized Overlap-Add) algorithm for smooth transitions
6. Sends processed audio to output device

Sources: [real-time-gui.py:952-1114]()

## Conclusion

The real-time voice conversion system provides a low-latency solution for transforming your voice into a target voice with minimal delay. By balancing quality and performance parameters, you can achieve natural-sounding voice conversion suitable for live applications such as gaming, streaming, and online meetings.

---

# Page: Voice Conversion Usage

# Voice Conversion Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.py](app.py)
- [inference.py](inference.py)

</details>



This document provides a comprehensive guide on how to use the voice conversion capabilities of Seed-VC. It covers regular voice conversion, singing voice conversion, and real-time voice conversion using both command-line interfaces and graphical user interfaces. For installation instructions, see [Installation and Setup](#1.1). For details on model architectures, see [Voice Conversion Models](#2).

## Voice Conversion Pipeline Overview

Voice conversion in Seed-VC follows a general pipeline that extracts content from source audio, style/timbre from reference audio, and synthesizes new audio that preserves the content of the source while adopting the voice characteristics of the reference. The system is designed for zero-shot operation, meaning it can convert voices without specific training on those voices.

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> ContentEncoder["Content Encoder<br/>(Whisper/XLSR/ASTRAL)"]
        Target --> ContentEncoder
        Target --> StyleEncoder["Style Extraction<br/>(CAMPPlus)"]
        Source --> F0Extract["F0 Extraction<br/>(RMVPE)"]
        Target --> F0Extract
    end
    
    subgraph "Voice Conversion"
        ContentEncoder --> LengthReg["Length Regulator"]
        F0Extract --> |"Optional"| LengthReg
        LengthReg --> DiffModel["Diffusion Model<br/>(DiT/CFM)"]
        StyleEncoder --> DiffModel
    end
    
    subgraph "Audio Synthesis"
        DiffModel --> Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
        Vocoder --> Output["Output Audio"]
    end
```

Sources: [README.md:38-45](), [inference.py:242-256]()

The Seed-VC system offers four different models designed for different voice conversion purposes:

| Version | Model Name | Purpose | Best For | Content Encoder | Vocoder |
|---------|------------|---------|----------|-----------------|---------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Voice Conversion (VC) | Real-time conversion | XLSR-large | HIFT |
| v1.0 | seed-uvit-whisper-small-wavenet | Voice Conversion (VC) | Offline conversion | Whisper-small | BigVGAN |
| v1.0 | seed-uvit-whisper-base | Singing Voice Conversion (SVC) | Singing voices | Whisper-small | BigVGAN |
| v2.0 | hubert-bsqvae-small | Voice & Accent Conversion (VC) | Suppressing source speaker traits | ASTRAL-Quantization | BigVGAN |

Sources: [README.md:38-45]()

## Command Line Interface

Seed-VC provides command-line interfaces for both V1 and V2 models to perform voice conversion.

### Regular Voice Conversion (V1)

For V1 models, use the `inference.py` script. This is suitable for both regular voice conversion and singing voice conversion depending on your parameter settings.

```mermaid
flowchart TD
    Start["Start"] --> LoadModels["load_models()"]
    LoadModels --> ProcessAudio["Process Source & Reference Audio"]
    ProcessAudio --> ExtractSemantics["Extract Semantic Content<br/>(semantic_fn)"]
    ProcessAudio --> ExtractStyle["Extract Style<br/>(campplus_model)"]
    
    ExtractSemantics --> CheckF0["F0 Condition?"]
    CheckF0 -->|"Yes"| ExtractF0["Extract F0<br/>(f0_fn)"]
    ExtractF0 --> AdjustF0["Adjust F0<br/>(Optional)"]
    CheckF0 -->|"No"| LengthRegulator["Length Regulation"]
    AdjustF0 --> LengthRegulator
    
    LengthRegulator --> DiffusionModel["Apply Diffusion Model<br/>(model.cfm.inference)"]
    ExtractStyle --> DiffusionModel
    DiffusionModel --> Vocoder["Apply Vocoder<br/>(vocoder_fn)"]
    Vocoder --> SaveOutput["Save Output Audio"]
    SaveOutput --> End["End"]
```

Sources: [inference.py:257-407]()

Basic command for voice conversion:

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

Key parameters:
- `--diffusion-steps`: Number of diffusion steps (default: 25, higher for better quality)
- `--length-adjust`: Length adjustment factor (default: 1.0)
- `--inference-cfg-rate`: Controls output content faithfulness (default: 0.7)
- `--f0-condition`: Whether to use F0 condition (set to True for singing voice conversion)
- `--auto-f0-adjust`: Auto-adjust source pitch to target pitch level
- `--semi-tone-shift`: Pitch shift in semitones for singing voice conversion

Sources: [README.md:51-77]()

### V2 Model Voice Conversion

For V2 models which offer improved voice and accent conversion, use the `inference_v2.py` script:

```bash
python inference_v2.py --source <source-wav> --target <reference-wav> --output <output-dir>
```

V2-specific parameters:
- `--intelligibility-cfg-rate`: Controls how clear the output linguistic content is (0.0-1.0)
- `--similarity-cfg-rate`: Controls how similar the output voice is to the reference (0.0-1.0)
- `--convert-style`: Whether to use AR model for accent & emotion conversion
- `--anonymization-only`: Ignore reference audio and anonymize source speech
- `--top-p`, `--temperature`, `--repetition-penalty`: Control AR model generation behavior

Sources: [README.md:79-95]()

## Web User Interfaces

Seed-VC provides several web user interfaces for different voice conversion needs.

```mermaid
flowchart TD
    subgraph "Web User Interfaces"
        AppVC["app_vc.py<br/>(Regular Voice Conversion)"] --> SeedVCWrapper["SeedVCWrapper"]
        AppSVC["app_svc.py<br/>(Singing Voice Conversion)"] --> SeedVCWrapper
        AppVCV2["app_vc_v2.py<br/>(V2 Voice & Style Conversion)"] --> V2Wrapper["VC Wrapper (V2)"]
        AppIntegrated["app.py<br/>(Integrated UI)"] --> SeedVCWrapper
        AppIntegrated --> V2Wrapper
    end
    
    subgraph "Conversion Functions"
        SeedVCWrapper --> ConvertVoiceV1["convert_voice()<br/>V1 Processing Pipeline"]
        V2Wrapper --> ConvertVoiceV2["convert_voice_with_streaming()<br/>V2 Processing Pipeline"]
    end
    
    subgraph "Shared Components"
        ConvertVoiceV1 --> ModelV1["V1 Models<br/>(DiT-based)"]
        ConvertVoiceV2 --> ModelV2["V2 Models<br/>(CFM/AR-based)"]
    end
```

Sources: [app.py:47-98]()

### Regular Voice Conversion Web UI

To launch the web UI for regular voice conversion:

```bash
python app_vc.py
```

This will start a Gradio interface on `http://localhost:7860/` where you can:
1. Upload source audio (the content you want to convert)
2. Upload reference audio (the voice you want to imitate)
3. Adjust parameters like diffusion steps and length adjustment
4. Run the conversion and receive both streaming and complete output

Sources: [README.md:98-106]()

### Singing Voice Conversion Web UI

For singing voice conversion, use:

```bash
python app_svc.py
```

This interface is specifically optimized for singing voice conversion with appropriate default parameters.

Sources: [README.md:107-112]()

### V2 Model Web UI

For V2 model interface which provides improved voice and accent conversion:

```bash
python app_vc_v2.py
```

This interface includes additional parameters specific to V2 models such as intelligibility and similarity CFG rates.

Sources: [README.md:114-121]()

### Integrated Web UI

To access all conversion models in a single interface:

```bash
python app.py --enable-v1 --enable-v2
```

This creates a tabbed interface with access to both V1 and V2 models. If you have limited memory, you can disable one set by removing either `--enable-v1` or `--enable-v2`.

Sources: [app.py:210-250](), [README.md:122-127]()

## Real-time Voice Conversion

Seed-VC supports real-time voice conversion with low latency, suitable for online meetings, gaming, and live streaming.

```mermaid
flowchart TD
    subgraph "Real-time GUI Components"
        GUI["real-time-gui.py"] --> AudioCapture["Audio Capture<br/>(Input Device)"]
        GUI --> VAD["Voice Activity Detection"]
        GUI --> Chunks["Audio Chunking"]
        GUI --> BufferMgmt["Buffer Management"]
        GUI --> Crossfade["Crossfade Mechanism"]
        GUI --> AudioOutput["Audio Output<br/>(Output Device)"]
    end
    
    subgraph "Processing Pipeline"
        AudioCapture --> VAD
        VAD --> |"Speech Detected"| Chunks
        Chunks --> |"Fixed Length Blocks"| VCEngine["Voice Conversion Engine<br/>(seed-uvit-tat-xlsr-tiny)"]
        VCEngine --> BufferMgmt
        BufferMgmt --> Crossfade
        Crossfade --> AudioOutput
    end
    
    AudioCapture -.-> |"Reference Audio<br/>(One-time)"| VCEngine
```

Sources: [README.md:129-156]()

To launch the real-time voice conversion GUI:

```bash
python real-time-gui.py
```

Key parameters for real-time conversion:
- `Diffusion Steps`: Usually set to 4-10 for fastest inference
- `Inference CFG Rate`: Controls output quality (set to 0.0 for 1.5x speed-up)
- `Block Time`: Time length of each audio chunk (must be greater than inference time)
- `Crossfade Length`: Time length of crossfade between audio chunks
- `Extra context`: Additional context for stability (increases inference time)

The overall latency is approximately: Block Time × 2 + Extra context (right) + Device delay (~100ms).

For best performance, we recommend using the `seed-uvit-tat-xlsr-tiny` model which is optimized for real-time applications.

Sources: [README.md:129-156]()

## Parameter Reference

### Common Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `diffusion-steps` | Number of diffusion steps | 10-50 | Higher values improve quality but increase processing time |
| `length-adjust` | Length adjustment factor | 0.5-2.0 | <1.0 speeds up speech, >1.0 slows down speech |
| `inference-cfg-rate` | Controls content faithfulness | 0.0-1.0 | Higher values preserve more source content |

### Singing Voice Conversion Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `f0-condition` | Enable F0 conditioning | True for singing | Must be True for singing voice conversion |
| `auto-f0-adjust` | Auto adjust pitch level | True/False | Matches source pitch to target pitch level |
| `semi-tone-shift` | Pitch shift amount | -24 to 24 | Shifts pitch by semitones (e.g., -12 for one octave down) |

### V2 Model Parameters

| Parameter | Description | Typical Values | Effect |
|-----------|-------------|----------------|--------|
| `intelligibility-cfg-rate` | Controls pronunciation clarity | 0.0-1.0 | Higher values improve intelligibility |
| `similarity-cfg-rate` | Controls voice similarity | 0.0-1.0 | Higher values increase similarity to reference |
| `convert-style` | Enable style conversion | True/False | When True, converts accent & emotion |
| `anonymization-only` | Anonymize without reference | True/False | When True, converts to "average voice" |
| `top-p` | Controls AR model diversity | 0.5-1.0 | Higher values increase output diversity |
| `temperature` | Controls AR model randomness | 0.7-1.2 | Higher values increase randomness |
| `repetition-penalty` | Penalizes repetition | 1.0-1.5 | Higher values reduce repetition |

Sources: [README.md:51-77](), [README.md:79-95](), [README.md:147-155]()

## Usage Examples

### Basic Voice Conversion

```bash
python inference.py \
  --source examples/source/source_s1.wav \
  --target examples/reference/s1p1.wav \
  --output ./output \
  --diffusion-steps 25 \
  --length-adjust 1.0 \
  --inference-cfg-rate 0.7 \
  --f0-condition False
```

### Singing Voice Conversion

```bash
python inference.py \
  --source examples/source/song_vocal.wav \
  --target examples/reference/voice_sample.wav \
  --output ./output \
  --diffusion-steps 50 \
  --length-adjust 1.0 \
  --inference-cfg-rate 0.7 \
  --f0-condition True \
  --auto-f0-adjust False \
  --semi-tone-shift 0
```

### V2 Voice and Accent Conversion

```bash
python inference_v2.py \
  --source examples/source/source_s1.wav \
  --target examples/reference/s1p1.wav \
  --output ./output \
  --diffusion-steps 30 \
  --length-adjust 1.0 \
  --intelligibility-cfg-rate 0.7 \
  --similarity-cfg-rate 0.7 \
  --convert-style true
```

Sources: [README.md:51-77](), [README.md:79-95]()

---

Voice conversion in Seed-VC is a flexible process that can be adapted to various use cases, from changing a speaking voice to match a reference speaker to converting singing voices while preserving musical qualities. The choice between V1 and V2 models, as well as the specific parameter settings, should be guided by your specific requirements for voice similarity, content preservation, and processing speed.

---

# Page: Regular Voice Conversion

# Regular Voice Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app_vc.py](app_vc.py)
- [inference.py](inference.py)

</details>



## Purpose and Scope

This document explains the process of regular (offline) voice conversion in Seed-VC, covering how to transform the voice characteristics of a source audio to match a reference voice while preserving the original linguistic content. For real-time voice conversion, see [Real-time Voice Conversion](#3.3). For singing voice conversion, see [Singing Voice Conversion](#4.2).

## System Overview

Regular voice conversion in Seed-VC follows a pipeline architecture that extracts content from source audio, style from reference audio, and synthesizes new audio combining the content with the target voice characteristics.

### Voice Conversion Pipeline

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Audio"]
        Target["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> ContentEncoder["Content Encoder<br/>(Whisper/XLSR)"]
        Source --> ToMel["Mel Spectrogram<br/>(to_mel)"]
        Target --> ContentEncoder
        Target --> StyleEncoder["Style Encoder<br/>(CAMPPlus)"]
        Target --> ToMel2["Mel Spectrogram<br/>(to_mel)"]
    end
    
    subgraph "Voice Conversion"
        ContentEncoder --> SemAlt["Source Content<br/>(S_alt)"]
        ContentEncoder --> SemOri["Reference Content<br/>(S_ori)"]
        SemAlt --> LengthReg["Length Regulator<br/>(model.length_regulator)"]
        SemOri --> PromptCond["Prompt Condition<br/>(model.length_regulator)"]
        ToMel --> TargetLength["Target Length"]
        TargetLength --> LengthReg
        LengthReg --> Cond["Condition"]
        PromptCond --> CatCond["Concatenated Condition"]
        Cond --> CatCond
        StyleEncoder --> Style["Style Vector"]
        ToMel2 --> Mel2["Reference Mel"]
        CatCond --> DiTModel["Diffusion Model<br/>(model.cfm.inference)"]
        Style --> DiTModel
        Mel2 --> DiTModel
    end
    
    subgraph "Audio Synthesis"
        DiTModel --> VCTarget["VC Target Mel"]
        VCTarget --> Vocoder["Vocoder<br/>(vocoder_fn)"]
        Vocoder --> Output["Output Audio"]
    end
```

Sources: [inference.py:257-407](), [app_vc.py:220-344]()

## Components

### Models

Seed-VC provides several model variants for voice conversion:

| Model Name | Purpose | Content Encoder | Vocoder | Parameters | Best Use Case |
|------------|---------|-----------------|---------|------------|--------------|
| seed-uvit-tat-xlsr-tiny | Voice Conversion | XLSR-large | HIFT | 25M | Real-time voice conversion |
| seed-uvit-whisper-small-wavenet | Voice Conversion | Whisper-small | BigVGAN | 98M | Regular voice conversion |
| seed-uvit-whisper-base | Singing Voice Conversion | Whisper-small | BigVGAN | 200M | Singing voice conversion |
| hubert-bsqvae-small (v2.0) | Voice & Accent Conversion | ASTRAL-Quantization | BigVGAN | 67M(CFM) + 90M(AR) | Suppressing source speaker traits |

For regular voice conversion, the recommended model is **seed-uvit-whisper-small-wavenet**.

Sources: [README.md:38-45]()

### Code Structure

```mermaid
flowchart TD
    subgraph "Entry Points"
        CLI["inference.py:main()"]
        WebUI["app_vc.py:voice_conversion()"]
    end
    
    subgraph "Model Loading"
        LoadModels["load_models()"]
        CLI --> LoadModels
        WebUI --> LoadModels
        
        LoadModels --> DiTModel["DiT Model"]
        LoadModels --> ContentEncoder["semantic_fn()"]
        LoadModels --> VocoderFn["vocoder_fn"]
        LoadModels --> StyleEncoder["campplus_model"]
        LoadModels --> MelSpec["to_mel function"]
    end
    
    subgraph "Processing Pipeline"
        LoadAudio["Load Audio & Preprocess"]
        ExtractContent["Extract Content<br/>(semantic_fn)"]
        ExtractMel["Generate Mel Spectrograms<br/>(to_mel)"]
        ExtractStyle["Extract Style Features<br/>(campplus_model)"]
        LengthRegulation["Length Regulation<br/>(model.length_regulator)"]
        DiffusionInference["Diffusion Inference<br/>(model.cfm.inference)"]
        GenerateAudio["Generate Audio<br/>(vocoder_fn)"]
        
        LoadAudio --> ExtractContent
        LoadAudio --> ExtractMel
        LoadAudio --> ExtractStyle
        ExtractContent --> LengthRegulation
        ExtractMel --> LengthRegulation
        LengthRegulation --> DiffusionInference
        ExtractStyle --> DiffusionInference
        DiffusionInference --> GenerateAudio
    end
    
    subgraph "Output Handling"
        GenerateAudio --> ProcessChunks["Process in Chunks"]
        ProcessChunks --> CrossfadeChunks["Crossfade Chunks<br/>(crossfade)"]
        CrossfadeChunks --> OutputAudio["Output Audio"]
    end
    
    CLI --> LoadAudio --> OutputAudio
    WebUI --> LoadAudio
    WebUI --> StreamingOutput["Stream Output<br/>(yield mp3_bytes)"]
    OutputAudio --> StreamingOutput
```

Sources: [inference.py:37-243](), [app_vc.py:17-205](), [inference.py:257-407](), [app_vc.py:220-344]()

## Voice Conversion Process

### 1. Loading Audio

The process begins by loading the source audio (to be converted) and reference audio (voice to imitate):

```python
source_audio = librosa.load(source, sr=sr)[0]
ref_audio = librosa.load(target_name, sr=sr)[0]
```

The reference audio is typically limited to a maximum of 25 seconds.

Sources: [inference.py:269-271](), [app_vc.py:226-227]()

### 2. Extracting Content and Style

#### Content Extraction
Both source and reference audio are resampled to 16kHz and passed through the content encoder:

```python
converted_waves_16k = torchaudio.functional.resample(source_audio, sr, 16000)
S_alt = semantic_fn(converted_waves_16k)  # Source content

ori_waves_16k = torchaudio.functional.resample(ref_audio, sr, 16000)
S_ori = semantic_fn(ori_waves_16k)  # Reference content
```

For longer audio (>30s), the system processes the source in chunks with overlapping regions.

#### Style Extraction
Style is extracted from the reference audio using the CAMPPlus model:

```python
feat2 = torchaudio.compliance.kaldi.fbank(ori_waves_16k, 
                                        num_mel_bins=80,
                                        dither=0,
                                        sample_frequency=16000)
feat2 = feat2 - feat2.mean(dim=0, keepdim=True)
style2 = campplus_model(feat2.unsqueeze(0))
```

Sources: [inference.py:284-323](), [app_vc.py:234-272]()

### 3. Length Regulation

Content features are regulated to match the desired output length:

```python
cond, _, codes, commitment_loss, codebook_loss = model.length_regulator(
    S_alt, ylens=target_lengths, n_quantizers=3, f0=shifted_f0_alt)

prompt_condition, _, codes, commitment_loss, codebook_loss = model.length_regulator(
    S_ori, ylens=target2_lengths, n_quantizers=3, f0=F0_ori)
```

This ensures that content aligns with the desired duration, controlled by the `length_adjust` parameter.

Sources: [inference.py:354-360](), [app_vc.py:279-280]()

### 4. Diffusion-based Voice Conversion

The regulated content and extracted style are combined using the diffusion model:

```python
cat_condition = torch.cat([prompt_condition, chunk_cond], dim=1)
vc_target = model.cfm.inference(
    cat_condition,
    torch.LongTensor([cat_condition.size(1)]).to(mel2.device),
    mel2, style2, None, diffusion_steps,
    inference_cfg_rate=inference_cfg_rate)
```

This transforms the content representation to match the target voice characteristics using a diffusion-based approach.

Sources: [inference.py:371-376](), [app_vc.py:292-297]()

### 5. Audio Synthesis

The converted mel-spectrogram is passed through the vocoder to generate the output waveform:

```python
vc_wave = vocoder_fn(vc_target.float()).squeeze()
```

For longer audio, the conversion is processed in chunks with crossfading applied between them.

Sources: [inference.py:378-400](), [app_vc.py:298-343]()

## Key Parameters

Regular voice conversion can be customized with several parameters:

| Parameter | Description | Default | Range | Effect |
|-----------|-------------|---------|-------|--------|
| `diffusion_steps` | Number of diffusion steps | 25 | 10-50 | Higher values improve quality but increase processing time |
| `length_adjust` | Length adjustment factor | 1.0 | 0.5-2.0 | <1.0 speeds up speech, >1.0 slows down speech |
| `inference_cfg_rate` | Classifier-free guidance rate | 0.7 | 0.0-1.0 | Controls trade-off between content preservation and style transfer |
| `f0_condition` | Pitch conditioning | False | True/False | Keep as False for regular VC (True for singing) |
| `auto_f0_adjust` | Auto-adjust source pitch | False | True/False | Adjust source pitch to target pitch level |
| `semi_tone_shift` | Pitch shift in semitones | 0 | -12 to +12 | Shift pitch up or down (primarily for singing) |

Sources: [README.md:51-77](), [inference.py:412-423](), [app_vc.py:358-364]()

## Using Regular Voice Conversion

### Command Line Interface

To use voice conversion from the command line:

```bash
python inference.py --source <source-wav> \
                  --target <reference-wav> \
                  --output <output-dir> \
                  --diffusion-steps 25 \
                  --length-adjust 1.0 \
                  --inference-cfg-rate 0.7
```

Additional options:
- `--checkpoint <path>`: Use a custom checkpoint
- `--config <path>`: Use a custom configuration
- `--fp16 True`: Enable FP16 inference for faster processing

Sources: [README.md:50-78](), [inference.py:412-425]()

### Web User Interface

Seed-VC provides a web-based interface for easy voice conversion:

```bash
python app_vc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

After running this command, open your browser to `http://localhost:7860/` to access the web UI.

The interface provides:
- Source audio upload/recording
- Reference audio upload/recording
- Parameter adjustment sliders
- Streaming audio output for immediate feedback
- Full audio output for the final result

Sources: [README.md:98-105](), [app_vc.py:346-381]()

### Processing Long Audio

For audio longer than 30 seconds, both interfaces automatically process the audio in chunks:

1. Source audio is divided into overlapping chunks
2. Each chunk is processed separately
3. Chunks are crossfaded at boundaries for smooth transitions
4. Final output is the concatenation of all chunks

This approach allows processing arbitrarily long audio while maintaining consistent quality.

Sources: [inference.py:274-400](), [app_vc.py:234-343]()

## Fine-tuning for Improved Results

For better voice conversion quality on specific speakers, Seed-VC supports fine-tuning with minimal requirements:
- Minimum 1 utterance per speaker
- Training takes as few as 100 steps (approximately 2 minutes on a T4 GPU)

For details on fine-tuning, see [Training and Fine-tuning](#5).

Sources: [README.md:10-12](), [README.md:162-217]()

---

# Page: Singing Voice Conversion

# Singing Voice Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app_svc.py](app_svc.py)

</details>



This page documents the singing voice conversion (SVC) functionality in Seed-VC, which allows you to transfer the timbre of a target singer to a source vocal track while preserving the musical content. Singing voice conversion has specific requirements compared to [Regular Voice Conversion](#4.1), including more precise pitch handling, higher audio quality, and specialized parameter settings.

Sources: [README.md:8-8](), [README.md:43-44]()

## System Architecture

Singing voice conversion uses a specialized model architecture designed to handle the unique characteristics of singing vocals, particularly the need for precise pitch control and higher audio fidelity.

```mermaid
flowchart LR
    subgraph "Input"
        Source["Source Singing Audio"]
        Target["Reference Voice Audio"]
    end
    
    subgraph "Feature Extraction"
        Source --> WhisperEncoder["Whisper-small\nContent Encoder"]
        Source --> RMVPE["RMVPE\nF0 Extractor"]
        Target --> WhisperEncoder
        Target --> CAMPPlus["CAMPPlus\nStyle Extractor"]
        Target --> RMVPE
    end
    
    subgraph "Voice Conversion"
        WhisperEncoder --> LengthReg["Length Regulator"]
        RMVPE --> F0Process["F0 Processing\n- Semitone shifting\n- Optional auto adjust"]
        F0Process --> LengthReg
        LengthReg --> DiT["DiT Model\n(uvit-whisper-base)"]
        CAMPPlus --> DiT
    end
    
    subgraph "Audio Synthesis"
        DiT --> BigVGAN["BigVGAN Vocoder\n(44.1kHz)"]
        BigVGAN --> Output["Converted Singing Voice"]
    end
```

Sources: [README.md:43-44](), [app_svc.py:65-72](), [app_svc.py:100-124](), [app_svc.py:200-204](), [app_svc.py:242-389]()

The SVC model architecture differs from the regular voice conversion model in several key ways:

| Feature | Singing Voice Conversion | Regular Voice Conversion |
|---------|--------------------------|--------------------------|
| Sampling Rate | 44.1 kHz | 22.05 kHz |
| Model Size | 200M parameters | 98M parameters |
| F0 Conditioning | Enabled by default | Disabled by default |
| Hidden Dimensions | 768 | 512 |
| Layers | 17 | 13 |
| Vocoder | BigVGAN | BigVGAN or HIFT |
| Diffusion Steps | 30-50 recommended | 10-25 recommended |

Sources: [README.md:40-45](), [README.md:55-57]()

## Using Singing Voice Conversion

### Web UI

The most user-friendly way to use singing voice conversion is through the dedicated web UI:

```bash
python app_svc.py --checkpoint <path-to-checkpoint> --config <path-to-config> --fp16 True
```

If you don't specify custom checkpoint and config paths, the system will automatically download the default singing voice conversion model (`seed-uvit-whisper-base`).

Sources: [README.md:107-112]()

### Command Line Interface

For batch processing or headless environments, you can use the command line interface:

```bash
python inference.py --source <source-wav> \
                    --target <reference-wav> \
                    --output <output-dir> \
                    --diffusion-steps 50 \
                    --f0-condition True \
                    --semi-tone-shift 0
```

Sources: [README.md:50-77]()

### Integrated Web UI

You can also access the singing voice conversion functionality through the integrated web UI, which provides access to both V1 and V2 models:

```bash
python app.py --enable-v1 --enable-v2
```

Sources: [README.md:122-127]()

## Parameters

The following parameters are particularly important for singing voice conversion:

```mermaid
flowchart TD
    subgraph "Singing Voice Conversion Parameters"
        DiffusionSteps["Diffusion Steps\n30-50 recommended for SVC"]
        F0Condition["F0 Condition\nShould be TRUE for SVC"]
        PitchShift["Semitone Shift\nAdjusts pitch in musical intervals"]
        AutoF0["Auto F0 Adjust\nNormally FALSE for SVC"]
        LengthAdjust["Length Adjust\nControls output tempo"]
        CFGRate["Inference CFG Rate\nSubtle influence on output"]
    end
    
    DiffusionSteps -->|"Higher values = better quality\nbut slower processing"| Quality
    F0Condition -->|"Enables pitch information\npreservation"| PitchControl
    PitchShift -->|"Positive = higher pitch\nNegative = lower pitch"| PitchControl
    AutoF0 -->|"Matches source to target\npitch level when TRUE"| PitchControl
    LengthAdjust -->|"<1.0 = faster\n>1.0 = slower"| TempoControl
    CFGRate -->|"Controls content\npreservation"| ContentControl
```

Sources: [README.md:52-61](), [app_svc.py:403-411]()

### Parameter Details

| Parameter | Description | Typical Value for SVC | Notes |
|-----------|-------------|------------------------|-------|
| Diffusion Steps | Controls quality vs. speed tradeoff | 30-50 | Higher = better quality but slower |
| F0 Condition | Enables pitch information preservation | True | Essential for singing conversion |
| Semitone Shift | Adjusts pitch in musical intervals | 0 | Range: -24 to +24 semitones |
| Auto F0 Adjust | Adjusts source pitch to target level | False | Generally not used for SVC |
| Length Adjust | Controls output tempo | 1.0 | <1.0 speeds up, >1.0 slows down |
| Inference CFG Rate | Controls content preservation | 0.7 | Range: 0.0-1.0 |

Sources: [README.md:52-61](), [app_svc.py:403-411]()

## Technical Implementation

The singing voice conversion process involves several key steps:

1. **Input Processing**: Load source and reference audio, resampling to 44.1 kHz for processing and 16 kHz for feature extraction

2. **Content Extraction**: Extract semantic content from source using Whisper-small encoder
   ```python
   S_alt = semantic_fn(converted_waves_16k)
   ```

3. **Style Extraction**: Extract voice characteristics from reference using CAMPPlus
   ```python
   style2 = campplus_model(feat2.unsqueeze(0))
   ```

4. **F0 (Pitch) Processing**:
   - Extract F0 from both source and reference using RMVPE
   - Optionally adjust source F0 to match reference voice level
   - Apply semitone shifting if requested
   ```python
   F0_ori = f0_fn(ref_waves_16k[0], thred=0.03)
   F0_alt = f0_fn(converted_waves_16k[0], thred=0.03)
   ```

5. **Length Regulation**: Adjust content sequence to target length
   ```python
   cond, _, codes, commitment_loss, codebook_loss = inference_module.length_regulator(S_alt, ylens=target_lengths, n_quantizers=3, f0=shifted_f0_alt)
   ```

6. **Voice Conversion**: Process through the diffusion model (DiT)
   ```python
   vc_target = inference_module.cfm.inference(cat_condition, torch.LongTensor([cat_condition.size(1)]).to(mel2.device), mel2, style2, None, diffusion_steps, inference_cfg_rate=inference_cfg_rate)
   ```

7. **Audio Synthesis**: Generate waveform using BigVGAN vocoder
   ```python
   vc_wave = vocoder_fn(vc_target.float()).squeeze().cpu()
   ```

Sources: [app_svc.py:242-387]()

### F0 Processing

F0 (fundamental frequency) processing is crucial for singing voice conversion. The system:

1. Extracts F0 contours from both source and reference audio
2. Optionally adjusts source F0 to match the reference level (using median values)
3. Applies semitone shifting when requested

```mermaid
flowchart LR
    subgraph "F0 Processing"
        SourceF0["Source F0 Extraction\nRMVPE"]
        TargetF0["Reference F0 Extraction\nRMVPE"]
        
        SourceF0 --> LogF0["Log F0 Conversion"]
        TargetF0 --> VoicedF0["Extract Voiced F0"]
        VoicedF0 --> MedianF0["Calculate Median F0"]
        
        LogF0 --> OptionalShift["Optional Level Shift\n(auto_f0_adjust=True)"]
        MedianF0 --> OptionalShift
        
        OptionalShift --> SemitoneShift["Semitone Shift\n(pitch_shift parameter)"]
        SemitoneShift --> FinalF0["Final Adjusted F0"]
    end
```

Sources: [app_svc.py:216-219](), [app_svc.py:294-319]()

### Streaming and Chunking

For long audio files, the system processes the audio in chunks with crossfading:

1. Source audio is split into manageable chunks
2. Each chunk is processed independently
3. Chunks are combined with crossfading to ensure smooth transitions
4. Audio is streamed progressively to the user interface

Sources: [app_svc.py:220-225](), [app_svc.py:331-388]()

## Best Practices

For optimal singing voice conversion results:

1. **Use high-quality inputs**: Clean, isolated vocals work best
2. **Set appropriate diffusion steps**: 30-50 for best quality
3. **Experiment with pitch shifting**: If the converted voice sounds unnatural, try adjusting the semitone shift
4. **Select appropriate reference**: Choose reference audio with clear voice and minimal background noise
5. **Keep F0 conditioning enabled**: This is essential for preserving melodic content
6. **Leave Auto F0 adjust disabled**: This helps preserve the original melodic contour
7. **Process in chunks**: For long songs, consider splitting into sections for better results

Sources: [README.md:416-420]()

## Limitations

Current limitations of the singing voice conversion system:

1. Limited range of vocal styles (may not perfectly handle extreme singing techniques)
2. May struggle with very rapid vocal passages or complex harmonizations
3. Processing long songs requires significant computational resources
4. Extremely high or low pitches may result in reduced quality

---

# Page: Advanced Usage and Parameters

# Advanced Usage and Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [README.md](README.md)
- [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml)
- [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml)
- [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml](configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml)
- [inference.py](inference.py)

</details>



This page provides a comprehensive guide to the advanced parameters and settings available in Seed-VC for fine-tuning voice conversion results. It covers parameters that control conversion quality, voice characteristics, performance, and specialized use cases such as singing voice conversion and real-time processing. For basic usage information, see [Regular Voice Conversion](#4.1) and [Singing Voice Conversion](#4.2).

## Common Parameters

The Seed-VC system offers various parameters that can be adjusted to customize the voice conversion process. These are accessible through both command-line interfaces and web UIs.

```mermaid
flowchart TD
    subgraph "Parameter Categories"
        Quality["Quality Control Parameters"]
        Performance["Performance Parameters"]
        Voice["Voice Characteristic Parameters"]
        Model["Model Selection Parameters"]
    end

    subgraph "Quality Control"
        Quality --> diffSteps["diffusion-steps"]
        Quality --> infCfg["inference-cfg-rate"]
    end

    subgraph "Performance"
        Performance --> fp16["fp16"]
        Performance --> compile["compile (V2)"]
    end

    subgraph "Voice Characteristics"
        Voice --> f0Cond["f0-condition"]
        Voice --> autoF0["auto-f0-adjust"]
        Voice --> semiTone["semi-tone-shift"]
        Voice --> lengthAdj["length-adjust"]
    end

    subgraph "Model Selection"
        Model --> checkpoint["checkpoint"]
        Model --> config["config"]
    end
```

Sources: [inference.py:412-424](), [README.md:64-77]()

### Diffusion Parameters

These parameters directly affect the quality and characteristics of the converted voice:

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `--diffusion-steps` | 25 | 4-50 | Controls generation quality. Higher values produce better quality at the cost of longer processing time. |
| `--inference-cfg-rate` | 0.7 | 0.0-1.0 | Controls the balance between content preservation and style transfer. |
| `--length-adjust` | 1.0 | 0.5-2.0 | Adjusts the speed of the output speech. Values <1.0 speed up speech, values >1.0 slow down speech. |

For most high-quality conversions, 25-30 diffusion steps provide a good balance between quality and processing time. For quick drafts or real-time applications, 4-10 steps can be used.

Example command with quality-focused settings:
```
python inference.py --source input.wav --target reference.wav --diffusion-steps 40 --inference-cfg-rate 0.7
```

Sources: [inference.py:255-269](), [README.md:64-71]()

### Performance Parameters

These parameters affect the computational efficiency:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--fp16` | True | Enables half-precision (16-bit) floating-point computation for faster processing with minimal quality loss. |
| `--compile` | False | (V2 model only) Compiles the model for faster execution, can provide ~6x speedup for AR model inference. |

Sources: [inference.py:36-39](), [README.md:120-121]()

## Voice Conversion Modes

```mermaid
flowchart TD
    subgraph "Voice Conversion Modes"
        regular["Regular VC"]
        singing["Singing VC"]
        realtime["Real-time VC"]
        accent["Accent/Style VC (V2)"]
    end

    subgraph "Parameters by Mode"
        regular --> regParams["Basic parameters"]
        singing --> singParams["f0-condition=True\nsemi-tone-shift"]
        realtime --> rtParams["Low diffusion-steps\nBlock Time configuration"]
        accent --> accentParams["convert-style=True\nAR model parameters"]
    end

    subgraph "Recommended Models"
        regular --> uvitWhisper["seed-uvit-whisper-small-wavenet"]
        singing --> uvitBase["seed-uvit-whisper-base"]
        realtime --> uvitXlsr["seed-uvit-tat-xlsr-tiny"]
        accent --> hubert["hubert-bsqvae-small (V2)"]
    end
```

Sources: [README.md:38-45](), [README.md:142-143]()

### Voice Characteristic Control

The Seed-VC system offers several parameters to control the voice characteristics of the conversion output:

| Parameter | Purpose |
|-----------|---------|
| `--f0-condition` | When set to True, preserves the pitch contour of the source audio, essential for singing voice conversion. |
| `--auto-f0-adjust` | When set to True, automatically adjusts the source pitch to match the target's overall pitch level. |
| `--semi-tone-shift` | Shifts the pitch of the output by the specified number of semitones. Useful for gender conversion or making voice higher/lower. |

Example for singing voice conversion with pitch shift:
```
python inference.py --source singing.wav --target reference.wav --f0-condition True --semi-tone-shift -2
```

Sources: [inference.py:243-245](), [README.md:72-75](), [EVAL.md:120]()

## V2 Model Advanced Parameters

The V2 model (hubert-bsqvae-small) offers additional parameters for more fine-grained control over the conversion process:

```mermaid
flowchart LR
    source["Source Audio"] --> arModel["AR Model\n(Optional)"]
    reference["Reference Audio"] --> styleExt["Style Extraction"]
    
    arModel --> styleOut["Style/Accent Output"]
    styleOut --> cfm["CFM Model"]
    styleExt --> cfm
    
    cfm --> vocoder["Vocoder"]
    vocoder --> output["Output Audio"]
    
    subgraph "Control Parameters"
        style["convert-style"]
        intel["intelligibility-cfg-rate"]
        sim["similarity-cfg-rate"]
        topp["top-p"]
        temp["temperature"]
        rep["repetition-penalty"]
    end
    
    style --> arModel
    intel --> cfm
    sim --> cfm
    topp --> arModel
    temp --> arModel
    rep --> arModel
```

Sources: [README.md:79-95]()

### Content and Style Balance

The V2 model offers separate control for content intelligibility and voice similarity:

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `--intelligibility-cfg-rate` | 0.7 | 0.0-1.0 | Controls how clear the output linguistic content is. Higher values preserve more source content. |
| `--similarity-cfg-rate` | 0.7 | 0.0-1.0 | Controls how similar the output voice is to the reference voice. Higher values make the voice more similar to the reference. |
| `--convert-style` | True | True/False | When True, uses AR model for accent & emotion conversion. When False, only converts timbre (voice quality). |
| `--anonymization-only` | False | True/False | When True, ignores reference audio and converts source to an "average voice" for anonymization. |

Sources: [README.md:86-89]()

### AR Model Parameters

The AR (autoregressive) model in V2 has parameters to control its behavior:

| Parameter | Default | Range | Purpose |
|-----------|---------|-------|---------|
| `--top-p` | 0.9 | 0.5-1.0 | Controls the diversity of the AR model output. Lower values make output more focused but less diverse. |
| `--temperature` | 1.0 | 0.7-1.2 | Controls the randomness of the AR model output. Higher values increase randomness. |
| `--repetition-penalty` | 1.0 | 1.0-1.5 | Penalizes repetition in the AR model output. Higher values reduce repetition. |

Sources: [README.md:90-92]()

## Real-time Voice Conversion Parameters

Real-time voice conversion requires balancing quality with latency. The following parameters can be adjusted in the real-time GUI:

```mermaid
flowchart TD
    subgraph "Real-time VC Pipeline"
        input["Input Audio"] --> vad["Voice Activity Detection"]
        vad --> buffer["Audio Buffering"]
        buffer --> process["Chunked Processing"]
        process --> crossfade["Crossfade Mechanism"]
        crossfade --> output["Output Audio"]
    end
    
    subgraph "Key Parameters"
        steps["Diffusion Steps\n(4-10)"]
        blockTime["Block Time\n(0.1-0.2s)"]
        cfgRate["Inference CFG Rate\n(0.0-0.7)"]
        promptLen["Max Prompt Length\n(1-3s)"]
        crossfadeLen["Crossfade Length\n(0.04s)"]
        contextL["Extra context (left)\n(2-3s)"]
        contextR["Extra context (right)\n(0.02s)"]
    end
    
    steps --> process
    blockTime --> buffer
    cfgRate --> process
    promptLen --> process
    crossfadeLen --> crossfade
    contextL --> process
    contextR --> process
```

Sources: [README.md:147-156]()

| Parameter | Recommended | Purpose |
|-----------|-------------|---------|
| `Diffusion Steps` | 4-10 | Lower values reduce quality but enable faster processing needed for real-time conversion. |
| `Inference CFG Rate` | 0.0-0.7 | Setting to 0.0 gains about 1.5x speed-up for real-time performance. |
| `Max Prompt Length` | 1.0-3.0s | Maximum length of reference audio to use. Lower values speed up inference but may reduce voice similarity. |
| `Block Time` | 0.15-0.20s | Length of each audio chunk for processing. Must be greater than the inference time per block. |
| `Crossfade Length` | 0.04s | Length of crossfade between audio chunks to smooth transitions. |
| `Extra context (left)` | 2.0-3.0s | Historical context for better conversion stability. Higher values increase processing time. |
| `Extra context (right)` | 0.02s | Future context for better conversion stability. Higher values increase latency. |

The total latency is approximately: `Block Time * 2 + Extra context (right) + ~100ms` device delay.

For the recommended model (seed-uvit-xlsr-tiny), the following settings work well on mid-range GPUs:

| Setting | Value |
|---------|-------|
| Diffusion Steps | 10 |
| Inference CFG Rate | 0.7 |
| Max Prompt Length | 3.0s |
| Block Time | 0.18s |
| Crossfade Length | 0.04s |
| Extra context (left) | 2.5s |
| Extra context (right) | 0.02s |

With these settings, the expected latency is around 430ms with inference time per chunk of about 150ms on an NVIDIA RTX 3060 Laptop GPU.

Sources: [README.md:139-143](), [README.md:147-156]()

## Performance Optimization

### Chunking and Streaming for Long Audio

For processing long audio files (>30 seconds), Seed-VC automatically applies chunking and streaming to manage memory usage and provide incremental output. This is handled by the code in [inference.py:279-308](), which divides the input into chunks with overlapping regions.

Parameters that affect chunking behavior:
- `max_context_window` - Determined by the sampling rate and hop length
- `overlap_frame_len` - Controls the overlap between chunks for smooth transitions

Sources: [inference.py:274-307](), [README.md:274-277]()

### Hardware Considerations

The model performance varies significantly based on hardware:

| Task | Minimum Recommended | Optimal |
|------|---------------------|---------|
| Regular Voice Conversion | 4GB VRAM GPU | 8GB+ VRAM GPU |
| Singing Voice Conversion | 6GB VRAM GPU | 8GB+ VRAM GPU |
| Real-time Voice Conversion | 4GB VRAM dedicated GPU | 6GB+ VRAM dedicated GPU |
| V2 Model Inference | 6GB VRAM GPU | 8GB+ VRAM GPU |

The `--fp16` flag should generally be enabled for all GPUs to improve performance. For V2 models, consider using the `--compile` flag on compatible hardware for significant speedups.

Note that running other GPU-intensive tasks (gaming, video playback) alongside real-time voice conversion may reduce performance.

Sources: [README.md:145-146](), [README.md:120-121]()

## Advanced Use Cases

### One-shot Speaker Fine-tuning

While the advanced parameters can significantly customize conversion results, for the absolute best quality on specific target speakers, consider using fine-tuning as described in [Training and Fine-tuning](#5).

After fine-tuning a model (which can be done with as little as one sample per speaker), you can use it by specifying the custom checkpoint path:

```
python inference.py --source input.wav --target reference.wav --checkpoint ./runs/your-run-name/ft_model.pth --config ./runs/your-run-name/config_file.yml
```

Sources: [README.md:214-216]()

### Cross-language Voice Conversion

The Seed-VC models (especially V2) support cross-language voice conversion. For best results:

1. Use a reference audio with clear pronunciation
2. For V2 model, enable `--convert-style true` to preserve accent
3. Adjust `--intelligibility-cfg-rate` to balance between source language clarity and target voice similarity

Sources: [README.md:88]()

### Voice Gender Transformation

To change the perceived gender of a voice:

1. Enable `--f0-condition true`
2. Use `--semi-tone-shift` parameter:
   - For male-to-female conversion: use positive values (+12 is typical)
   - For female-to-male conversion: use negative values (-12 is typical)
3. Consider using `--auto-f0-adjust true` to better match the target voice's pitch range

Sources: [EVAL.md:120](), [inference.py:327-347]()

## Parameter Recommendations by Use Case

| Use Case | Model | Critical Parameters | Recommended Values |
|----------|-------|---------------------|-------------------|
| High-quality Speech | seed-uvit-whisper-small-wavenet | diffusion-steps<br>inference-cfg-rate | 30-50<br>0.7 |
| Fast Conversion | seed-uvit-whisper-small-wavenet | diffusion-steps<br>fp16 | 4-10<br>True |
| Singing Voice | seed-uvit-whisper-base | f0-condition<br>diffusion-steps<br>semi-tone-shift | True<br>30-50<br>[-12 to +12] |
| Real-time VC | seed-uvit-tat-xlsr-tiny | diffusion-steps<br>Block Time | 4-10<br>Adjust to hardware |
| Accent Conversion | hubert-bsqvae-small (V2) | convert-style<br>intelligibility-cfg-rate<br>similarity-cfg-rate | True<br>0.7<br>0.7 |
| Voice Anonymization | hubert-bsqvae-small (V2) | anonymization-only | True |

Sources: [README.md:38-46](), [README.md:64-95](), [README.md:147-156]()

## Troubleshooting

If you encounter issues with the voice conversion quality:

1. **Poor speaker similarity**: Try increasing `--inference-cfg-rate` (V1) or `--similarity-cfg-rate` (V2) and using a longer reference audio
2. **Muffled or unclear speech**: Try increasing `--diffusion-steps` or `--intelligibility-cfg-rate` (V2)
3. **Artifacts in singing voice**: Enable `--f0-condition true` and increase diffusion steps
4. **Choppy real-time conversion**: Reduce `--diffusion-steps` or increase `Block Time` to ensure inference time is less than block time
5. **Out-of-memory errors**: Reduce batch size or use chunking for long files

For issues with the real-time GUI:
- Install VB-CABLE to route audio from GUI output to a virtual microphone
- For macOS, ensure Python is installed with Tkinter support

Sources: [README.md:246-247]()

By understanding and adjusting these advanced parameters, you can fine-tune Seed-VC to achieve optimal voice conversion results for your specific use case, whether it's high-quality offline conversion, real-time applications, or specialized tasks like singing voice conversion.

---

# Page: Training and Fine-tuning

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This page documents the training and fine-tuning process for Seed-VC models. Seed-VC supports fine-tuning on custom data to improve voice conversion quality for specific speakers. The fine-tuning process is designed to be efficient, requiring minimal data (as little as 1 utterance per speaker) and training time (as few as 100 steps, approximately 2 minutes on a T4 GPU).

For information on dataset preparation, see [Dataset Preparation](#5.1). For details on evaluating model performance, see [Evaluation](#6).

## Training System Architecture

The training system in Seed-VC consists of several interconnected components that work together to fine-tune voice conversion models.

```mermaid
flowchart TD
    subgraph "Training Data"
        Dataset["Custom Speech Dataset"]
    end

    subgraph "Data Processing"
        DataLoader["FT_Dataset"]
        Preprocessor["Audio Preprocessing"]
        FeatureExtractor["Feature Extraction"]
    end

    subgraph "Model Components"
        ContentEncoder["Content Encoder<br/>(XLSR/Whisper)"]
        StyleExtractor["Style Extractor<br/>(CAMPPlus)"]
        F0Extractor["F0 Extractor<br/>(RMVPE)"]
        Converter["ToneColorConverter"]
        LengthRegulator["Length Regulator"]
        DiTModel["DiT Model (CFM)"]
        Vocoder["Vocoder<br/>(HIFT/BigVGAN/HiFiGAN)"]
    end

    subgraph "Training Loop"
        Optimizer["AdamW Optimizer"]
        LossFunction["CFM Loss + Regularization"]
        Checkpointing["Model Checkpointing"]
    end

    Dataset --> DataLoader
    DataLoader --> Preprocessor
    Preprocessor --> FeatureExtractor
    FeatureExtractor --> ContentEncoder
    FeatureExtractor --> StyleExtractor
    FeatureExtractor --> F0Extractor
    ContentEncoder --> LengthRegulator
    F0Extractor --> LengthRegulator
    LengthRegulator --> DiTModel
    StyleExtractor --> DiTModel
    Converter --> DiTModel
    DiTModel --> LossFunction
    LossFunction --> Optimizer
    Optimizer --> Checkpointing
    Checkpointing --> DiTModel
```

Sources: [train.py:21-397](), [README.md:162-197]()

## Training Process Components

The training system is built around the `Trainer` class which orchestrates all aspects of the fine-tuning process:

```mermaid
classDiagram
    class Trainer {
        +__init__(config_path, pretrained_ckpt_path, data_dir, etc.)
        +build_sv_model(device, config)
        +build_f0_fn(device, config)
        +build_converter(device, config)
        +build_vocoder(device, config)
        +build_semantic_fn(device, config)
        +train_one_step(batch)
        +train_one_epoch()
        +train()
    }
    
    class FT_Dataset {
        +__init__(data_dir, spect_params, sr, etc.)
        +__getitem__(idx)
        +__len__()
    }
    
    class ContentEncoder {
        +Whisper/XLSR variants
    }
    
    class DiTModel {
        +length_regulator
        +cfm
    }
    
    Trainer --> FT_Dataset : uses
    Trainer --> ContentEncoder : builds
    Trainer --> DiTModel : trains
```

Sources: [train.py:21-398]()

### Data Loading

The training process uses the `FT_Dataset` class to load audio data from a specified directory. Key features of the data loading process include:

- Support for various audio formats (`.wav`, `.flac`, `.mp3`, `.m4a`, `.opus`, `.ogg`)
- Automatic filtering of audio files based on length (1-30 seconds)
- Dynamic batch creation with similar-length audio files

Sources: [train.py:53-59](), [README.md:165-170]()

### Model Components

The training process initializes and uses several model components:

1. **Speaker Verification Model (CAMPPlus)**: Extracts speaker embeddings from audio
2. **F0 Extraction Model (RMVPE)**: Extracts pitch information (optional, used for singing voice conversion)
3. **ToneColorConverter**: Provides voice manipulation for training data augmentation
4. **Vocoder (HIFT/BigVGAN/HiFiGAN)**: Converts spectrograms back to audio
5. **Speech Content Encoder (XLSR/Whisper)**: Extracts linguistic content features

Sources: [train.py:120-232]()

### Training Loop

The training loop consists of the following steps:

1. Prepare audio batch and extract features
2. Generate perturbed speech using ToneColorConverter
3. Extract speech content features from original and perturbed speech
4. Optionally extract F0 features if using F0 conditioning
5. Apply length regulation to match feature sequences
6. Create prompts by combining features
7. Extract style vectors from prompt segments
8. Calculate loss using the Conditional Flow Matching (CFM) model
9. Apply backpropagation and update model parameters

Sources: [train.py:234-342](), [train.py:344-397]()

## Training a Custom Model

To fine-tune a Seed-VC model on your own data, follow these steps:

1. **Prepare your dataset**: Collect audio files (1-30 seconds each) and place them in a directory. No specific file structure is required, but ensure audio quality is high and background noise is minimal.

2. **Choose a base model**: Select one of the provided model configurations:
   - `config_dit_mel_seed_uvit_xlsr_tiny.yml` for real-time voice conversion
   - `config_dit_mel_seed_uvit_whisper_small_wavenet.yml` for offline voice conversion
   - `config_dit_mel_seed_uvit_whisper_base_f0_44k.yml` for singing voice conversion

3. **Run the training script** with appropriate parameters:

```bash
python train.py 
--config <path-to-config> 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
```

The key parameters include:
- `config`: Path to model configuration file
- `dataset-dir`: Path to directory containing audio files
- `run-name`: Name for this training run (used for saving checkpoints)
- `batch-size`: Number of samples per batch (adjust based on GPU memory)
- `max-steps`: Maximum number of training steps
- `max-epochs`: Maximum number of training epochs
- `save-every`: Interval for saving checkpoints
- `num-workers`: Number of workers for data loading (set to 0 for Windows)

Sources: [README.md:162-197](), [train.py:401-437]()

## Training Parameters and Optimization

The training process uses the AdamW optimizer with a learning rate of 0.00001. Gradient clipping is applied to prevent instability during training. The loss function combines the Conditional Flow Matching (CFM) loss with commitment and codebook regularization terms.

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| Learning Rate | 0.00001 | Base learning rate for optimizer |
| Batch Size | 2 (customizable) | Number of samples per batch |
| Gradient Clipping | 10.0 | Maximum gradient norm |
| Loss Smoothing Rate | 0.99 | EMA rate for loss reporting |
| Commitment Loss Weight | 0.05 | Weight for commitment loss |
| Codebook Loss Weight | 0.15 | Weight for codebook loss |

Sources: [train.py:68-71](), [train.py:327-340]()

## Checkpoint Management

The training system automatically manages checkpoints:

1. Checkpoints are saved at regular intervals specified by `save-every`
2. The system maintains the most recent two checkpoints to save disk space
3. A final model is saved as `ft_model.pth` at the end of training
4. Training can be resumed from the latest checkpoint if interrupted

The checkpoint files are stored in the directory specified by `log_dir/run_name`.

Sources: [train.py:360-380](), [train.py:391-397]()

## V2 Model Training

For V2 models, a different training script (`train_v2.py`) is used with similar parameters but some additional features:

```bash
accelerate launch train_v2.py 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
--train-cfm
```

The V2 training script supports multi-GPU training through the Hugging Face Accelerate library.

Sources: [README.md:199-211]()

## Model Variants and Use Cases

Seed-VC offers several model variants for different use cases:

| Version | Model Name | Purpose | Speech Content Encoder | Vocoder | Parameters | Special Features |
|---------|------------|---------|------------------------|---------|------------|------------------|
| v1.0 | seed-uvit-tat-xlsr-tiny | Real-time VC | XLSR-large | HIFT | 25M | Optimized for real-time use |
| v1.0 | seed-uvit-whisper-small-wavenet | Offline VC | Whisper-small | BigVGAN | 98M | Better quality for offline use |
| v1.0 | seed-uvit-whisper-base | Singing VC | Whisper-small | BigVGAN | 200M | F0 conditioning for singing |
| v2.0 | hubert-bsqvae-small | Voice & Accent VC | ASTRAL-Quantization | BigVGAN | 67M(CFM) + 90M(AR) | Better source suppression |

When fine-tuning, choose the model that best matches your use case requirements.

Sources: [README.md:37-45]()

## Using Fine-tuned Models

After training, the fine-tuned model can be used for inference:

1. The final model is saved as `ft_model.pth` in the directory `./runs/<run-name>/`
2. The configuration file is copied to the same directory
3. To use the model, specify the checkpoint and config paths in the inference commands:

```bash
python inference.py --source <source-wav> --target <reference-wav> --output <output-dir> --checkpoint ./runs/<run-name>/ft_model.pth --config ./runs/<run-name>/<config-file>
```

Similar parameters can be used with the web UI:

```bash
python app_vc.py --checkpoint ./runs/<run-name>/ft_model.pth --config ./runs/<run-name>/<config-file>
```

Sources: [README.md:212-216](), [README.md:99-112]()

---

# Page: Dataset Preparation

# Dataset Preparation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ft_dataset.py](data/ft_dataset.py)
- [train.py](train.py)

</details>



This document explains how to prepare audio datasets for training and fine-tuning Seed-VC voice conversion models. Seed-VC is designed to work with minimal data requirements, needing as little as one utterance per speaker for effective fine-tuning.

For information about the actual training process, see [Training Process](#5.2).

## Dataset Requirements

Seed-VC has flexible dataset requirements, making it easy to prepare data for training:

| Aspect | Requirement |
|--------|-------------|
| File formats | `.wav`, `.mp3`, `.flac`, `.ogg`, `.m4a`, `.opus` |
| Duration | 1-30 seconds per audio file |
| Sample rate | Will be automatically resampled to the required rate |
| Speaker labeling | Not required (handled automatically) |
| Data amount | Minimum 1 utterance per speaker |

### Audio Quality Considerations

While Seed-VC can work with limited data, better results are achieved with:
- Clean recordings with minimal background noise
- Consistent recording conditions
- Clear pronunciation
- Good audio quality (higher bitrate and minimal compression artifacts)

Sources: [data/ft_dataset.py:10-13](), [README.md:165-170]()

## Dataset Organization

Seed-VC doesn't require any specific folder structure for datasets. The data loader automatically walks through the specified directory and its subdirectories to find all audio files with supported formats.

```mermaid
flowchart TD
    subgraph "Dataset Directory"
        RootDir["Dataset Root Directory"]
        RootDir --> Files1["Audio Files (.wav, .mp3, etc.)"]
        RootDir --> SubDir1["Subdirectory 1"]
        RootDir --> SubDir2["Subdirectory 2"]
        SubDir1 --> Files2["More Audio Files"]
        SubDir2 --> Files3["More Audio Files"]
    end
```

The dataset loading process:

```mermaid
flowchart LR
    subgraph "FT_Dataset Loading Process"
        DataPath["Dataset Path"] --> Walk["Walk Through Directory"]
        Walk --> Filter["Filter Audio Files"]
        Filter --> Files["List of Audio Paths"]
        
        AudioPath["Single Audio Path"] --> LoadAudio["Load Audio (librosa)"]
        LoadAudio --> CheckDuration["Check Duration (1-30s)"]
        CheckDuration -->|"Valid"| Resample["Resample to Target SR"]
        CheckDuration -->|"Invalid"| Skip["Skip & Load Another"]
        Resample --> Convert["Convert to Mel-spectrogram"]
        Convert --> Return["Return Wave & Mel"]
    end
```

Sources: [data/ft_dataset.py:18-69](), [README.md:165-170]()

## Dataloader Creation Process

When training Seed-VC, the dataset is processed through a dataloader that prepares batches of audio for training:

```mermaid
flowchart TD
    Dataset["FT_Dataset"] --> Collate["Collate Function"]
    Collate --> SortLength["Sort by Mel Length"]
    SortLength --> Create["Create Tensors"]
    Create --> Pad["Pad to Max Length"]
    Pad --> Batch["Return Batch"]
    
    subgraph "Returned Batch Contents"
        direction LR
        Waves["waves (B, max_wave_length)"]
        Mels["mels (B, n_mels, max_mel_length)"]
        WaveLengths["wave_lengths (B)"]
        MelLengths["mel_lengths (B)"]
    end
```

Sources: [data/ft_dataset.py:72-108]()

## Example Dataset Preparation

Here's a practical example of how to prepare and organize your dataset:

1. **Collect audio files**
   - Record or gather audio samples of target speakers
   - Each file should be 1-30 seconds in length

2. **Organize files**
   - Place all files in a single directory or organize in subdirectories
   - Example structure:
     ```
     dataset/
     ├── speaker1/
     │   ├── sample1.wav
     │   ├── sample2.mp3
     │   └── ...
     ├── speaker2/
     │   ├── sample1.flac
     │   └── ...
     └── misc_samples/
         ├── sample1.ogg
         └── ...
     ```

3. **Check audio quality**
   - Remove any files with significant noise or poor recording quality
   - Trim silences if necessary

Sources: [README.md:165-170]()

## Training Data Processing Pipeline

When training Seed-VC models, the dataset is processed through several steps:

```mermaid
flowchart LR
    subgraph "Dataset Processing Pipeline"
        Audio["Audio Files"] --> Load["Load & Resample"]
        Load --> MelSpec["Convert to Mel-spectrogram"]
        
        MelSpec --> SemanticTokens["Extract Semantic Tokens\n(XLSR/Whisper/ASTRAL)"]
        
        MelSpec --> StyleVectors["Extract Style Vectors\n(CAMPPlus)"]
        
        Audio -->|"If f0_condition=True"| F0["Extract F0 (RMVPE)"]
        
        SemanticTokens --> LengthReg["Length Regulation"]
        F0 -->|"Optional"| LengthReg
        
        LengthReg --> DiT["DiT/CFM Training"]
        StyleVectors --> DiT
    end
```

The training process automatically handles all necessary conversions:
- Resampling to 16kHz for content extraction
- Resampling to 22kHz for style extraction
- Converting audio to mel-spectrograms for model training

Sources: [train.py:234-342]()

## Configuration Parameters

When preparing your dataset, you can customize these parameters in the configuration file:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `sr` | Target sample rate | 22050 |
| `n_fft` | FFT size for spectrograms | 1024 |
| `win_length` | Window length for FFT | 1024 |
| `hop_length` | Hop length between windows | 256 |
| `n_mels` | Number of mel bands | 80 |
| `fmin` | Minimum frequency | 0 |
| `fmax` | Maximum frequency | 8000 |

These parameters affect how your audio is converted to mel-spectrograms for training.

Sources: [data/ft_dataset.py:34-43]()

## Using the Dataset for Training

To use your prepared dataset for training, use the following command:

```bash
python train.py 
--config <path-to-config> 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
```

Where:
- `dataset-dir` is the path to your prepared dataset directory

For V2 model training:

```bash
accelerate launch train_v2.py 
--dataset-dir <path-to-data>
--run-name <run-name>
--batch-size 2
--max-steps 1000
--max-epochs 1000
--save-every 500
--num-workers 0
--train-cfm
```

Sources: [README.md:177-209]()

## Troubleshooting

Common issues when preparing datasets:

1. **Audio files not detected**: Ensure files have supported extensions (.wav, .mp3, .flac, .ogg, .m4a, .opus)
2. **Files skipped during training**: Check if audio durations are within the 1-30 second range
3. **Poor training results**: 
   - Ensure audio is clean with minimal background noise
   - Check for consistent recording conditions
   - Make sure you have enough diverse samples per speaker

Sources: [data/ft_dataset.py:60-62]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document provides a detailed explanation of the training process for Seed-VC voice conversion models. It covers how to prepare data, configure training parameters, and execute the training pipeline for both V1 and V2 models. For information about dataset preparation, see [Dataset Preparation](#5.1).

## Overview of Training Process

Seed-VC supports both fine-tuning pre-trained models and training from scratch. The system offers remarkable efficiency with:
- Minimal data requirements (as little as 1 utterance per speaker)
- Extremely fast training (minimum 100 steps, ~2 minutes on T4 GPU)
- Single or multi-speaker training capabilities

The training process activates various components including content encoders (XLSR/Whisper/ASTRAL), style extractors (CAMPPlus), F0 extractors (RMVPE), and vocoders (HIFT/BigVGAN/HiFiGAN) to train the core diffusion models.

Sources: [README.md:162-216]()

## Training Workflow

```mermaid
flowchart TD
    subgraph "Setup Phase"
        trainArgs["Parse Training Arguments<br/>train.py/train_v2.py"]
        configLoad["Load Configuration<br/>yaml config files"]
        modelInit["Initialize Models<br/>Trainer.__init__"]
        dataLoad["Load Dataset<br/>FT_Dataset"]
    end
    
    subgraph "Training Loop"
        epochLoop["Epoch Loop<br/>Trainer.train"]
        batchLoop["Batch Loop<br/>Trainer.train_one_epoch"]
        processBatch["Process Batch<br/>Trainer.train_one_step"]
        
        extractFeatures["Extract Features<br/>(Speaker, Content, F0)"]
        lengthRegulation["Length Regulation"]
        diffusionStep["Diffusion Training Step"]
        optStep["Optimizer Step"]
        
        checkSave["Checkpoint Saving<br/>Every save_every steps"]
        logMetrics["Log Metrics<br/>Every log_interval steps"]
    end
    
    subgraph "Final Phase"
        saveFinal["Save Final Model<br/>ft_model.pth"]
    end
    
    trainArgs --> configLoad --> modelInit --> dataLoad
    dataLoad --> epochLoop
    
    epochLoop --> batchLoop
    batchLoop --> processBatch
    processBatch --> extractFeatures --> lengthRegulation --> diffusionStep --> optStep --> batchLoop
    
    batchLoop --> checkSave
    batchLoop --> logMetrics
    
    epochLoop --> saveFinal
```

This diagram illustrates the high-level training workflow in the Seed-VC system.

Sources: [train.py:344-397](), [train.py:382-398]()

## Model Architecture During Training

```mermaid
flowchart LR
    subgraph "Input Processing"
        audioInput["Input Audio Batch"]
        waves16k["waves_16k"]
        waves22k["waves_22k"]
        convertedWaves["converted_waves"]
    end
    
    subgraph "Feature Extraction"
        semanticFn["semantic_fn<br/>(XLSR/Whisper)"]
        f0Fn["f0_fn<br/>(RMVPE)"]
        styleExtractor["sv_fn<br/>(CAMPPlus)"]
        toneColorConverter["tone_color_converter<br/>(OpenVoice)"]
    end
    
    subgraph "Training Components"
        lengthRegulator["model.length_regulator"]
        cfmModel["model.cfm<br/>(Conditional Flow Matching)"]
    end
    
    audioInput --> waves16k & waves22k
    waves22k --> toneColorConverter
    toneColorConverter --> convertedWaves
    convertedWaves --> waves16k
    
    waves16k --> semanticFn --> S_ori & S_alt
    waves16k --> f0Fn --> F0_ori
    waves16k --> styleExtractor --> y
    
    S_ori & F0_ori --> lengthRegulator --> ori_cond
    S_alt & F0_ori --> lengthRegulator --> alt_cond
    
    ori_cond & alt_cond --> |"Combined by prompt length"| cond
    cond & y --> cfmModel --> loss
```

This diagram shows the data flow during the training process, illustrating how audio features are extracted and processed through the model.

Sources: [train.py:234-342]()

## Training Setup and Execution

### Prerequisites

Before starting training, ensure you have:
1. Prepared your dataset (1-30 second audio clips in supported formats)
2. Selected an appropriate model configuration
3. Sufficient GPU resources (training works on consumer GPUs)

### Command Line Arguments

The training process is controlled through several key command-line arguments:

| Argument | Description | Default | Example |
|----------|-------------|---------|---------|
| `--config` | Configuration file path | config_dit_mel_seed_uvit_xlsr_tiny.yml | configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml |
| `--dataset-dir` | Path to dataset directory | required | /path/to/dataset |
| `--run-name` | Name for this training run | my_run | my_custom_model |
| `--batch-size` | Batch size for training | 2 | 4 |
| `--max-steps` | Maximum training steps | 1000 | 2000 |
| `--max-epochs` | Maximum training epochs | 1000 | 100 |
| `--save-every` | Save checkpoint interval | 500 | 200 |
| `--num-workers` | Data loading workers | 0 | 4 |

Sources: [train.py:401-437](), [README.md:178-198]()

### Executing Training

For V1 models:
```bash
python train.py --config <path-to-config> --dataset-dir <path-to-data> --run-name <run-name>
```

For V2 models:
```bash
accelerate launch train_v2.py --dataset-dir <path-to-data> --run-name <run-name> --train-cfm
```

Sources: [README.md:178-209]()

## Core Training Process

### Model Initialization

The training process begins with initializing various components:

1. **Model Components**:
   - Voice conversion model (DiT for V1, CFM/AR for V2)
   - Content/speech encoder (XLSR/Whisper/ASTRAL)
   - Speaker embedding model (CAMPPlus)
   - F0 extractor (RMVPE) if using pitch conditioning
   - Vocoder (HIFT/BigVGAN/HiFiGAN)

2. **Optimizers and Schedulers**:
   - Adam optimizer with learning rate scheduling
   - Gradient clipping for stable training

Sources: [train.py:21-132](), [train.py:60-67]()

### Training Loop

```mermaid
sequenceDiagram
    participant Trainer
    participant DataLoader as FT_Dataset DataLoader
    participant Model as Voice Conversion Model
    participant Encoders as Content/Style Encoders
    participant Optimizer
    
    Trainer->>DataLoader: Get audio batch
    DataLoader->>Trainer: waves, mels, wave_lengths, mel_input_length
    
    Trainer->>Encoders: Extract speaker embeddings (CAMPPlus)
    Trainer->>Encoders: Extract reference embeddings (from DB)
    Trainer->>Encoders: Generate converted audio (tone_color_converter)
    
    Trainer->>Encoders: Extract content features S_ori, S_alt (semantic_fn)
    
    alt If f0_condition is True
        Trainer->>Encoders: Extract F0 features (RMVPE)
    end
    
    Trainer->>Model: Length regulation (S_alt, F0_ori) → alt_cond
    Trainer->>Model: Length regulation (S_ori, F0_ori) → ori_cond
    
    Trainer->>Trainer: Create prompt with random length
    Trainer->>Trainer: Combine ori_cond and alt_cond based on prompt
    
    Trainer->>Encoders: Extract style vectors (sv_fn)
    Trainer->>Model: CFM training (x, target_lengths, prompt_len, cond, y)
    Model->>Trainer: Loss
    
    Trainer->>Optimizer: Zero gradients
    Trainer->>Optimizer: Backward pass
    Trainer->>Optimizer: Clip gradients
    Trainer->>Optimizer: Step optimizer
    Trainer->>Optimizer: Step scheduler
    
    alt If save_interval reached
        Trainer->>Trainer: Save checkpoint
    end
```

The training loop consists of the following steps for each batch:

1. **Data Preparation**:
   - Load audio batch from the dataloader
   - Resample audio to appropriate sampling rates (16kHz, 22kHz)
   - Extract speaker embeddings and convert to reference voice

2. **Feature Extraction**:
   - Extract semantic content tokens using content encoder
   - Extract F0 features if pitch conditioning is enabled
   - Apply length regulation to align features with target length

3. **Diffusion Model Training**:
   - Create a prompt with random length for conditional generation
   - Combine original and converted conditions based on prompt
   - Extract style vectors for conditioning
   - Train the CFM model with the prepared features

4. **Optimization**:
   - Compute loss and backpropagate
   - Apply gradient clipping
   - Update model parameters
   - Update learning rate scheduler

5. **Checkpoint Saving**:
   - Save model checkpoints at regular intervals
   - Maintain a limited number of recent checkpoints
   - Save final model after training completion

Sources: [train.py:234-342](), [train.py:344-374]()

## Key Training Parameters

### Configuration Files

The training configuration is specified in YAML files located in the `configs/presets/` directory. These files contain essential parameters like:
- Model architecture details (dimensions, layers)
- Preprocessing parameters (sampling rate, mel spectrogram settings)
- Speech tokenizer settings
- Vocoder settings
- F0 conditioning options

Sources: [README.md:172-176]()

### Data Augmentation

During training, several data augmentation techniques are employed:

1. **Voice Conversion-based Augmentation**:
   - Random reference voice selection from speaker database
   - Voice conversion to generate perturbed content
   - This improves robustness to different speaking styles

2. **Prompt Length Randomization**:
   - Random prompt lengths are used during training
   - 10% probability of zero-length prompt (zero-shot learning)
   - Helps model generalize to different prompt lengths

Sources: [train.py:250-298]()

## Model Saving and Resumption

Training checkpoints are saved as:
- Periodic checkpoints: `DiT_epoch_XXXXX_step_XXXXX.pth`
- Final model: `ft_model.pth`

The checkpoints contain:
- Model state dictionaries
- Optimizer states
- Scheduler states
- Current iteration and epoch

If training is interrupted, it can be resumed by running the same command, as the system automatically detects and loads the latest checkpoint.

Sources: [train.py:358-396]()

## V1 vs V2 Training Differences

While both V1 and V2 models follow similar training principles, there are some key differences:

| Feature | V1 Model (DiT) | V2 Model (CFM/AR) |
|---------|----------------|-------------------|
| Content Encoder | XLSR/Whisper | ASTRAL-Quantization |
| Architecture | Diffusion Transformer | Conditional Flow Matching + AR Model |
| Training Script | train.py | train_v2.py |
| Multi-GPU Support | Limited | Full (via accelerate) |
| Style Control | Implicit | Explicit with AR model |

V2 model training features a two-stage process with AR model training for accent/style and CFM for voice timbre.

Sources: [README.md:38-45](), [README.md:199-210]()

## Conclusion

The Seed-VC training process is designed to be flexible and efficient, supporting both zero-shot inference and fine-tuning. The system's low data requirements and fast training times make it accessible even with limited resources, while still producing high-quality voice conversion results.

For details on evaluating your trained models, please refer to the [Evaluation](#6) section.

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baselines/dnsmos/dnsmos_computor.py](baselines/dnsmos/dnsmos_computor.py)
- [baselines/dnsmos/model_v8.onnx](baselines/dnsmos/model_v8.onnx)
- [baselines/dnsmos/sig_bak_ovr.onnx](baselines/dnsmos/sig_bak_ovr.onnx)
- [eval.py](eval.py)

</details>



This document explains the evaluation methods used in Seed-VC to assess voice conversion quality. The evaluation framework includes metrics for speaker similarity, content preservation, and audio quality. It provides technical details about how to run evaluations and interpret the results.

## Overview of the Evaluation Framework

The Seed-VC evaluation framework measures three key aspects of voice conversion:

1. **Speaker Similarity** - How closely the converted voice resembles the target speaker
2. **Content Preservation** - How well the linguistic content is preserved during conversion
3. **Audio Quality** - The overall quality and naturalness of the converted speech

These evaluations help quantify the performance of voice conversion models and allow for comparison between different approaches.

```mermaid
flowchart TD
    subgraph "Evaluation Pipeline"
        SourceAudio["Source Audio"]
        TargetAudio["Reference Audio"]
        ConvertedAudio["Converted Audio"]
        
        SourceAudio --> VoiceConversion["Voice Conversion"]
        TargetAudio --> VoiceConversion
        VoiceConversion --> ConvertedAudio
        
        ConvertedAudio --> SpeakerSim["Speaker Similarity Evaluation"]
        TargetAudio --> SpeakerSim
        
        ConvertedAudio --> ContentEval["Content Preservation Evaluation"]
        SourceAudio --> ContentEval
        
        ConvertedAudio --> QualityEval["Audio Quality Evaluation"]
        
        SpeakerSim --> Results["Evaluation Results"]
        ContentEval --> Results
        QualityEval --> Results
    end
```

Sources: [eval.py:43-64](). [eval.py:267-304]()

## Evaluation Components

The evaluation system consists of multiple components that work together to analyze different aspects of the converted audio:

```mermaid
flowchart LR
    subgraph "Speaker Similarity"
        XVectors["X-Vector Extractors"]
        XVectors --> WavLM["WavLM-based"]
        XVectors --> Resemblyzer["Resemblyzer"]
        XVectors --> WavLMLarge["WavLM-large"]
    end
    
    subgraph "Content Preservation"
        ASR["ASR Model\n(HuBERT-large-LS960-ft)"]
        Metrics["Error Metrics"]
        ASR --> Metrics
        Metrics --> WER["Word Error Rate"]
        Metrics --> CER["Character Error Rate"]
    end
    
    subgraph "Audio Quality"
        DNSMOS["DNSMOS Computer"]
        DNSMOS --> SIG["Signal Quality (SIG)"]
        DNSMOS --> BAK["Background Quality (BAK)"]
        DNSMOS --> OVR["Overall Quality (OVR)"]
    end
```

Sources: [eval.py:246-268](). [eval.py:385-419](). [eval.py:422-425]()

## Speaker Similarity Evaluation

Speaker similarity metrics assess how well the voice characteristics of the target speaker are captured in the converted audio. The evaluation script supports three different speaker verification models:

1. **WavLM X-Vector** - Uses the `microsoft/wavlm-base-plus-sv` model to extract speaker embeddings
2. **Resemblyzer** - Uses the VoiceEncoder from the resemblyzer library for speaker embedding extraction
3. **WavLM-large** - A fine-tuned WavLM-large model for speaker verification (default option)

The embeddings from both the reference and converted audio are extracted and compared using cosine similarity. Higher values indicate better similarity between the converted and target voices.

```python
# Example of similarity calculation using WavLM
ref_embeddings = wavlm_model(**ref_inputs).embeddings
ref_embeddings = torch.nn.functional.normalize(ref_embeddings, dim=-1).cpu()

vc_embeddings = wavlm_model(**vc_inputs).embeddings
vc_embeddings = torch.nn.functional.normalize(vc_embeddings, dim=-1).cpu()

similarity = torch.nn.functional.cosine_similarity(ref_embeddings, vc_embeddings, dim=-1)
```

Sources: [eval.py:246-266](). [eval.py:352-380]()

## Content Preservation Evaluation

Content preservation is evaluated using Automatic Speech Recognition (ASR) to transcribe both the source and converted audio, then calculating error rates between the transcriptions:

1. **Word Error Rate (WER)** - The percentage of words that are incorrectly recognized
2. **Character Error Rate (CER)** - The percentage of characters that are incorrectly recognized

Lower WER and CER values indicate better preservation of the linguistic content. The evaluation also calculates these metrics for the original source audio against its ground truth transcript to establish a baseline.

```mermaid
flowchart TD
    SourceAudio["Source Audio"] --> SourceASR["ASR Model\n(HuBERT-large)"]
    SourceASR --> SourceTranscription["Source Transcription"]
    
    ConvertedAudio["Converted Audio"] --> ConvertedASR["ASR Model\n(HuBERT-large)"]
    ConvertedASR --> ConvertedTranscription["Converted Transcription"]
    
    GroundTruth["Ground Truth Transcript"] --> WER_CER_GT["WER/CER Calculation\n(GT vs Source)"]
    SourceTranscription --> WER_CER_GT
    
    GroundTruth --> WER_CER_VC["WER/CER Calculation\n(GT vs Converted)"]
    ConvertedTranscription --> WER_CER_VC
    
    WER_CER_GT --> Results["Evaluation Results"]
    WER_CER_VC --> Results
```

Sources: [eval.py:267-269](). [eval.py:386-420]()

## Audio Quality Evaluation

Audio quality is assessed using DNSMOS (Deep Noise Suppression Mean Opinion Score), a model-based approach to predict subjective quality ratings. The DNSMOS Computer provides three key metrics:

1. **SIG** - Signal quality, measuring speech distortion (higher is better)
2. **BAK** - Background quality, measuring the level of background noise (higher is better)
3. **OVR** - Overall quality, a combined measure of speech quality (higher is better)

These scores are on a scale from 1 to 5, with higher values indicating better quality.

```mermaid
flowchart LR
    ConvertedAudio["Converted Audio"] --> Preprocessing["Audio Preprocessing\n(16kHz Resampling)"]
    Preprocessing --> SegmentExtraction["Audio Segmentation\n(9.01s segments)"]
    SegmentExtraction --> MelSpec["Mel-Spectrogram\nExtraction"]
    
    MelSpec --> DNSMOSModel["DNSMOS Models\n(ONNX)"]
    DNSMOSModel --> RawScores["Raw Scores"]
    RawScores --> PolyFit["Polynomial\nCalibration"]
    
    PolyFit --> FinalScores["Final DNSMOS Scores"]
    FinalScores --> SIG["Signal Quality (SIG)"]
    FinalScores --> BAK["Background Quality (BAK)"]
    FinalScores --> OVR["Overall Quality (OVR)"]
```

Sources: [eval.py:42-61](). [baselines/dnsmos/dnsmos_computor.py:26-130]()

## Running Evaluations

The evaluation script (`eval.py`) can be run with various parameters to configure the evaluation process. Here's the basic usage:

```
python eval.py --source <source_dir> --target <target_dir> --output <output_dir>
```

Key parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--source` | Directory containing source audio files | `./examples/libritts-test-clean/` |
| `--target` | Directory containing target audio files | `./examples/reference/` |
| `--output` | Directory for saving converted audio and results | `./examples/eval/converted/` |
| `--diffusion-steps` | Number of diffusion steps for inference | 30 |
| `--length-adjust` | Length adjustment factor | 1.0 |
| `--inference-cfg-rate` | Classifier-free guidance rate | 0.7 |
| `--xvector-extractor` | Speaker embedding extractor to use | `wavlm-large` |
| `--baseline` | Baseline method to compare with | `""` (Seed-VC) |
| `--max-samples` | Maximum number of samples to process | 20 |
| `--remove-prompt` | Whether to remove the prompt | `False` |

Sources: [eval.py:540-554]()

## Evaluation Process Details

The evaluation process follows these steps:

1. **Model Loading**: Load all necessary models for voice conversion and evaluation
2. **Audio Conversion**: For each source-target pair, perform voice conversion
3. **Speaker Similarity**: Calculate cosine similarity between converted and target speaker embeddings
4. **Content Preservation**: Compare transcriptions using WER and CER metrics
5. **Audio Quality**: Compute DNSMOS scores for the converted audio
6. **Results Collection**: Average metrics and save detailed results

```mermaid
sequenceDiagram
    participant S as Source Audio
    participant T as Target Audio
    participant VC as Voice Conversion
    participant SV as Speaker Verification
    participant ASR as ASR System
    participant DNSMOS as DNSMOS Computer
    participant R as Results

    S->>VC: Source Content
    T->>VC: Target Voice
    VC->>+SV: Converted Audio
    T->>SV: Reference Audio
    SV-->>-R: Speaker Similarity

    S->>ASR: Ground Truth
    VC->>+ASR: Converted Audio
    ASR-->>-R: WER/CER

    VC->>+DNSMOS: Converted Audio
    DNSMOS-->>-R: Quality Scores (SIG/BAK/OVR)
```

Sources: [eval.py:244-462]()

## Interpreting Evaluation Results

The evaluation script outputs several metrics that should be interpreted as follows:

### Speaker Similarity

- **Cosine Similarity**: Values range from -1 to 1, with higher values indicating better similarity
- **Typical range**: 0.5 to 0.9 for successful voice conversion
- **Target**: As close to 1.0 as possible

### Content Preservation (WER/CER)

- **WER/CER**: Values range from 0 to 1 (or 0% to 100%), with lower values indicating better content preservation
- **Baseline**: Compare against the WER/CER of the original source audio (GT WER/CER)
- **Target**: As close to the GT WER/CER as possible

### Audio Quality (DNSMOS)

- **SIG/BAK/OVR**: Values range from 1 to 5, with higher values indicating better quality
- **Typical ranges**:
  - SIG: 3.0-4.5 (good signal quality)
  - BAK: 3.0-4.5 (low background noise)
  - OVR: 3.0-4.5 (good overall quality)
- **Target**: As high as possible

The evaluation script saves detailed results in the output directory, including:
- Converted audio files
- Individual similarity scores
- Per-file and average WER/CER results
- DNSMOS quality scores

Sources: [eval.py:426-461]()

## Comparing with Baseline Methods

The evaluation script supports comparing Seed-VC with other baseline methods (such as OpenVoice and CosyVoice). When a baseline is specified, the same evaluation metrics are computed for the baseline method, allowing for direct comparison.

```python
# Example of baseline conversion
if baseline == "openvoice":
    from baselines.openvoice import convert as openvoice_convert
    ref_waves_16k, vc_wave_16k = openvoice_convert(source_path, target_path, "temp.wav")
elif baseline == "cosyvoice":
    from baselines.cosyvoice import convert as cosyvoice_convert
    ref_waves_16k, vc_wave_16k = cosyvoice_convert(source_path, target_path, "temp.wav")
```

To evaluate against a baseline, use the `--baseline` parameter:

```
python eval.py --source <source_dir> --target <target_dir> --output <output_dir> --baseline <baseline_name>
```

Sources: [eval.py:323-329]()

## Summary

The evaluation framework in Seed-VC provides a comprehensive assessment of voice conversion quality by measuring:

1. **Speaker Similarity** - How well the target speaker's voice characteristics are captured
2. **Content Preservation** - How accurately the linguistic content is preserved
3. **Audio Quality** - The overall naturalness and quality of the converted speech

These metrics together provide a thorough understanding of the performance of the voice conversion system and enable comparison with other approaches.

Sources: [eval.py]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/audio.py](modules/audio.py)
- [modules/campplus/DTDNN.py](modules/campplus/DTDNN.py)
- [modules/campplus/layers.py](modules/campplus/layers.py)
- [modules/diffusion_transformer.py](modules/diffusion_transformer.py)
- [modules/flow_matching.py](modules/flow_matching.py)
- [modules/length_regulator.py](modules/length_regulator.py)
- [modules/rmvpe.py](modules/rmvpe.py)

</details>



This page provides detailed technical information about the core components and architecture of the Seed-VC voice conversion system. It serves as a reference for developers who want to understand the implementation details, API interfaces, and internal workings of the system. For user guides on how to use the system, see [Voice Conversion Usage](#4).

## Core System Architecture

The Seed-VC system consists of several interconnected components that work together to perform voice conversion. The diagram below shows the key code modules and their relationships:

```mermaid
graph TD
    subgraph "Feature Extraction"
        RMVPE["RMVPE
        F0 Extraction"]
        CAMPPlus["CAMPPlus
        Style Extraction"]
    end
    
    subgraph "Core Models"
        DiT["DiT
        Diffusion Transformer"]
        CFM["CFM
        Conditional Flow Matching"]
        LengthRegulator["InterpolateRegulator
        Content/Length Adaptation"]
    end
    
    subgraph "Audio Processing"
        MelSpectrogram["MelSpectrogram
        Conversion"]
        AudioUtils["Audio Utilities
        Load/Normalize/Compress"]
    end
    
    RMVPE --> DiT
    RMVPE --> CFM
    CAMPPlus --> DiT
    CAMPPlus --> CFM
    LengthRegulator --> DiT
    LengthRegulator --> CFM
    MelSpectrogram --> RMVPE
    AudioUtils --> MelSpectrogram
```

Sources: [modules/diffusion_transformer.py](), [modules/flow_matching.py](), [modules/rmvpe.py](), [modules/length_regulator.py](), [modules/campplus/DTDNN.py](), [modules/audio.py]()

## Model Architectures

### Diffusion Transformer (DiT)

The Diffusion Transformer (DiT) is a core architecture used in the V1 model of Seed-VC. It implements a transformer-based diffusion model for voice conversion.

```mermaid
classDiagram
    class DiT {
        +in_channels
        +out_channels
        +transformer: Transformer
        +t_embedder: TimestepEmbedder
        +style_in: Linear
        +x_embedder: Linear
        +content_type: str
        +cond_embedder: Embedding
        +cond_projection: Linear
        +forward(x, prompt_x, x_lens, t, style, cond, mask_content)
    }
    
    class Transformer {
        +layers: ModuleList
        +norm: AdaptiveLayerNorm
        +freqs_cis: Tensor
        +causal_mask: Tensor
        +setup_caches(max_batch_size, max_seq_length)
        +forward(x, c, input_pos, mask, context)
    }
    
    class TransformerBlock {
        +attention: Attention
        +feed_forward: FeedForward
        +attention_norm: AdaptiveLayerNorm
        +ffn_norm: AdaptiveLayerNorm
        +forward(x, c, input_pos, freqs_cis, mask)
    }
    
    class Attention {
        +wqkv: Linear
        +wo: Linear
        +n_head: int
        +head_dim: int
        +forward(x, freqs_cis, mask, input_pos)
    }
    
    class FeedForward {
        +w1: Linear
        +w3: Linear
        +w2: Linear
        +forward(x)
    }
    
    class TimestepEmbedder {
        +mlp: Sequential
        +forward(t)
    }
    
    class StyleEmbedder {
        +embedding_table: Embedding
        +style_in: Linear
        +forward(labels, train)
    }
    
    DiT *-- Transformer
    DiT *-- TimestepEmbedder
    DiT *-- StyleEmbedder
    Transformer *-- TransformerBlock
    TransformerBlock *-- Attention
    TransformerBlock *-- FeedForward
```

Sources: [modules/diffusion_transformer.py:407-537]()

#### Key Components

1. **Transformer Architecture**: The DiT model is built around a transformer architecture with self-attention mechanisms, modified to work with diffusion models.

2. **Conditioning Mechanisms**:
   - **Time Conditioning**: The model uses a `TimestepEmbedder` to encode timesteps as embeddings
   - **Style Conditioning**: Style information from the CAMPPlus model is integrated into the model
   - **Content Conditioning**: The model can be conditioned on either discrete or continuous content representations

3. **Processing Pipeline**:
   ```
   Input → Content/Style/Time Embeddings → Transformer → Final Layer → Output
   ```

4. **Attention Mechanism**: Uses a specialized attention module that applies rotary positional embeddings (RoPE) to queries and keys for improved position awareness.

5. **AdaptiveLayerNorm**: Custom layer normalization that allows for conditioning through shift and scale parameters.

Sources: [modules/diffusion_transformer.py:30-48](), [modules/diffusion_transformer.py:194-260]()

### Conditional Flow Matching (CFM)

Conditional Flow Matching (CFM) is used in the V2 model of Seed-VC, implementing a flow-based approach to voice conversion.

```mermaid
classDiagram
    class BASECFM {
        +sigma_min: float
        +in_channels: int
        +criterion: Loss
        +zero_prompt_speech_token: bool
        +inference(mu, x_lens, prompt, style, f0, n_timesteps, temperature)
        +solve_euler(x, x_lens, prompt, mu, style, f0, t_span)
        +forward(x1, x_lens, prompt_lens, mu, style)
    }
    
    class CFM {
        +estimator: DiT
        +__init__(args)
    }
    
    BASECFM <|-- CFM
    CFM *-- DiT
```

Sources: [modules/flow_matching.py:11-156](), [modules/flow_matching.py:159-167]()

#### Inference Process

The CFM model uses an Euler solver to generate outputs through the following process:

1. **Initialization**: Start with Gaussian noise and optional reference prompt
2. **ODE Solving**: Apply the Euler method to solve the differential equation
   ```python
   # Simplified from solve_euler method
   for step in range(1, len(t_span)):
       dt = t_span[step] - t_span[step - 1]
       dphi_dt = estimator(x, prompt_x, x_lens, t, style, mu)
       x = x + dt * dphi_dt
       t = t + dt
   ```
3. **Classifier-Free Guidance**: Optionally apply guidance during generation for better control

Sources: [modules/flow_matching.py:30-112]()

## Feature Extraction Components

### RMVPE (Robust Mel-spectrum Vocal Pitch Estimator)

RMVPE is an advanced F0 (fundamental frequency) extraction model that is more robust than traditional methods like CREPE or JDC.

```mermaid
classDiagram
    class RMVPE {
        +mel_extractor: MelSpectrogram
        +model: E2E
        +cents_mapping: array
        +infer_from_audio(audio, thred)
        +infer_from_audio_batch(audio, thred)
        +mel2hidden(mel)
        +decode(hidden, thred)
        +to_local_average_cents(salience, thred)
    }
    
    class E2E {
        +unet: DeepUnet
        +cnn: Conv2d
        +fc: Sequential
        +forward(mel)
    }
    
    class DeepUnet {
        +encoder: Encoder
        +intermediate: Intermediate
        +decoder: Decoder
        +forward(x)
    }
    
    class MelSpectrogram {
        +mel_basis
        +hann_window
        +forward(audio, keyshift, speed, center)
    }
    
    RMVPE *-- MelSpectrogram
    RMVPE *-- E2E
    E2E *-- DeepUnet
```

Sources: [modules/rmvpe.py:483-637](), [modules/rmvpe.py:330-400]()

#### RMVPE Processing Pipeline

1. **Mel Spectrogram Extraction**: Audio is converted to mel spectrograms
2. **Feature Extraction**: A UNet-based architecture extracts features from the mel spectrogram
3. **F0 Prediction**: The model outputs pitch predictions in cents
4. **Conversion to Hz**: Cents are converted to Hz for use in the voice conversion models

Sources: [modules/rmvpe.py:551-580]()

### CAMPPlus Style Encoder

CAMPPlus is a speaker verification model that has been repurposed to extract style embeddings for voice conversion.

```mermaid
classDiagram
    class CAMPPlus {
        +head: FCM
        +xvector: Sequential
        +stats: StatsPool
        +dense: DenseLayer
        +forward(x, x_lens)
    }
    
    class FCM {
        +conv1: Conv2d
        +bn1: BatchNorm2d
        +layer1
        +layer2
        +conv2: Conv2d
        +bn2: BatchNorm2d
        +forward(x)
    }
    
    class CAMDenseTDNNBlock {
        +forward(x)
    }
    
    class StatsPool {
        +forward(x, x_lens)
    }
    
    class DenseLayer {
        +linear: Conv1d
        +nonlinear
        +forward(x)
    }
    
    CAMPPlus *-- FCM
    CAMPPlus *-- StatsPool
    CAMPPlus *-- DenseLayer
    CAMPPlus o-- CAMDenseTDNNBlock
```

Sources: [modules/campplus/DTDNN.py:50-138](), [modules/campplus/layers.py:166-194]()

#### Key CAMPPlus Components

1. **Feature Extraction**: The FCM (Front-end Convolutional Module) extracts frame-level features from the input spectrogram
2. **TDNN Blocks**: Time-Delay Neural Network blocks capture temporal information
3. **CAM Layers**: Context-Aware Module layers provide attentional weighting of features
4. **Statistics Pooling**: Converts frame-level features to utterance-level by computing mean and standard deviation
5. **Dense Layer**: Projects pooled features to the final embedding dimension

Sources: [modules/campplus/DTDNN.py:13-49](), [modules/campplus/layers.py:84-124]()

## Data Processing Components

### InterpolateRegulator (Length Regulation)

The `InterpolateRegulator` handles the adjustment of sequence lengths and content encoding to synchronize inputs of different temporal dimensions.

```mermaid
classDiagram
    class InterpolateRegulator {
        +sampling_ratios: Tuple
        +interpolate: bool
        +model: Sequential
        +embedding: Embedding
        +is_discrete: bool
        +content_in_proj: Linear
        +f0_embedding: Embedding
        +f0_condition: bool
        +forward(x, ylens, n_quantizers, f0)
    }
```

Sources: [modules/length_regulator.py:28-141]()

#### Key Functionalities

1. **Length Adjustment**: Resamples sequences to match target lengths using interpolation
2. **Discrete/Continuous Handling**: Supports both discrete tokens and continuous representations
3. **F0 Conditioning**: Optionally incorporates F0 information into the content representation
4. **Vector Quantization**: Can apply VQ to continuous representations for improved modeling

Sources: [modules/length_regulator.py:118-140]()

### Audio Processing

The audio processing modules handle conversion between waveforms and spectral representations.

```mermaid
classDiagram
    class MelSpectrogram {
        +n_fft: int
        +hop_length: int
        +win_length: int
        +sampling_rate: int
        +n_mel_channels: int
        +mel_basis: dict
        +hann_window: dict
        +forward(audio, keyshift, speed, center)
    }
```

Sources: [modules/audio.py:406-482](), [modules/rmvpe.py:406-482]()

#### Key Audio Processing Functions

| Function | Purpose |
|----------|---------|
| `mel_spectrogram()` | Converts audio waveforms to mel spectrograms |
| `dynamic_range_compression()` | Applies logarithmic compression to spectrograms |
| `dynamic_range_decompression()` | Reverses compression for audio synthesis |
| `spectral_normalize_torch()` | Normalizes spectrogram magnitudes |
| `load_wav()` | Loads audio files into numpy arrays |

Sources: [modules/audio.py:10-82]()

## Integration and Data Flow

The following diagram illustrates how data flows through the Seed-VC system during inference:

```mermaid
flowchart TD
    subgraph "Input"
        source["Source Audio"]
        reference["Reference Audio"]
    end
    
    subgraph "Feature Extraction"
        mel1["mel_spectrogram()"]
        mel2["mel_spectrogram()"]
        
        source --> mel1
        reference --> mel2
        
        mel1 --> rmvpe["RMVPE.infer_from_audio()"]
        mel2 --> rmvpe2["RMVPE.infer_from_audio()"]
        mel2 --> camp["CAMPPlus.forward()"]
        
        rmvpe --> f0["F0 Feature"]
        rmvpe2 --> ref_f0["Reference F0"]
        camp --> style["Style Embedding"]
    end
    
    subgraph "Content Encoding"
        mel1 --> content["Content Encoder"]
        content --> reg["InterpolateRegulator.forward()"]
        f0 --> reg
    end
    
    subgraph "Voice Conversion"
        reg --> model_input["Model Input"]
        style --> model_input
        ref_f0 --> model_input
        
        model_input --> dit_or_cfm["DiT/CFM Model"]
        dit_or_cfm --> converted["Converted Representation"]
    end
    
    converted --> output["Output Audio"]
```

Sources: [modules/flow_matching.py:30-54](), [modules/diffusion_transformer.py:486-536]()

## Key API Reference

### Diffusion Transformer

```python
# DiT model forward method
def forward(self, x, prompt_x, x_lens, t, style, cond, mask_content=False):
    # x: Input mel spectrogram
    # prompt_x: Optional prompt for guiding generation
    # x_lens: Lengths of each sequence in the batch
    # t: Diffusion timestep
    # style: Style embeddings from CAMPPlus
    # cond: Content conditioning
    # mask_content: Whether to mask content for classifier-free guidance
    # Returns: Predicted noise or signal
```

Sources: [modules/diffusion_transformer.py:486-536]()

### Conditional Flow Matching

```python
# CFM inference method
@torch.inference_mode()
def inference(self, mu, x_lens, prompt, style, f0, n_timesteps, temperature=1.0, inference_cfg_rate=0.5):
    # mu: Content embeddings
    # x_lens: Lengths of each sequence
    # prompt: Optional reference prompt
    # style: Style embeddings
    # f0: Fundamental frequency features
    # n_timesteps: Number of diffusion steps
    # temperature: Temperature for noise scaling
    # inference_cfg_rate: Classifier-free guidance rate
    # Returns: Generated mel spectrogram
```

Sources: [modules/flow_matching.py:30-54]()

### RMVPE

```python
# RMVPE inference method
def infer_from_audio(self, audio, thred=0.03):
    # audio: Input audio waveform
    # thred: Confidence threshold for F0 detection
    # Returns: F0 contour in Hz
```

Sources: [modules/rmvpe.py:554-580]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [EVAL.md](EVAL.md)
- [configs/config.json](configs/config.json)
- [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml)
- [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml)
- [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml](configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml)

</details>



## Purpose and Scope

This document provides a comprehensive guide to the configuration files used in the Seed-VC voice conversion system. Configuration files serve as the central control mechanism for defining model architecture, training parameters, and inference settings. They allow users to customize the behavior of the system without modifying the code directly.

This page covers the structure and parameters of both YAML-based model configuration files and JSON-based runtime configuration files. For information about training and fine-tuning processes that use these configurations, see [Training Process](#5.2).

## Configuration File Types and Locations

Seed-VC uses two main types of configuration files:

1. **Model Configuration Files** (YAML): Located in the `configs/presets/` directory, these files define model architecture, training parameters, and preprocessing settings.
2. **Runtime Configuration Files** (JSON): Located in the `configs/` directory, these files control real-time inference settings.

```mermaid
flowchart TD
    subgraph "Seed-VC Configuration System"
        ConfigFiles["Configuration Files"]
        ConfigFiles --> ModelConfigs["Model Configurations<br/>(YAML)"]
        ConfigFiles --> RuntimeConfigs["Runtime Configurations<br/>(JSON)"]
        
        ModelConfigs --> V1Configs["V1 Model Configs<br/>(DiT-based)"]
        ModelConfigs --> V2Configs["V2 Model Configs<br/>(CFM/AR-based)"]
        
        V1Configs --> WhisperConfigs["Whisper-based<br/>Configs"]
        V1Configs --> XLSRConfigs["XLSR-based<br/>Configs"]
        
        RuntimeConfigs --> RTInference["Real-time<br/>Inference Settings"]
    end
```

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml](), [configs/config.json]()

## Model Configuration Structure (YAML)

Model configuration files follow a hierarchical structure with several main sections. The following diagram illustrates the structure of a typical model configuration file:

```mermaid
classDiagram
    class "Configuration File" {
        log_dir: string
        save_freq: int
        log_interval: int
        save_interval: int
        device: string
        epochs: int
        batch_size: int
        batch_length: int
        max_len: int
        pretrained_model: string
        pretrained_encoder: string
        load_only_params: bool
    }
    
    class "preprocess_params" {
        sr: int
        spect_params: object
    }
    
    class "model_params" {
        dit_type: string
        reg_loss_type: string
        timbre_shifter: object
        vocoder: object
        speech_tokenizer: object
        style_encoder: object
        length_regulator: object
        DiT: object
        wavenet: object
    }
    
    class "loss_params" {
        base_lr: float
        lambda_mel: float
        lambda_kl: float
    }
    
    "Configuration File" --> "preprocess_params"
    "Configuration File" --> "model_params"
    "Configuration File" --> "loss_params"
```

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml]()

## Main Configuration Sections

### General Parameters

These parameters control logging, checkpointing, and general training settings:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `log_dir` | Directory to save logs | `"./runs"` |
| `save_freq` | Frequency of model saving (in epochs) | `1` |
| `log_interval` | Interval for logging training metrics | `10` |
| `save_interval` | Interval for saving model checkpoints | `1000` |
| `device` | Computing device for training | `"cuda"` |
| `epochs` | Number of training epochs | `1000` |
| `batch_size` | Batch size for training | `2` |
| `batch_length` | Maximum duration of audio in a batch (seconds) | `100` |
| `max_len` | Maximum number of frames | `80` |
| `pretrained_model` | Path to pretrained model file | `"DiT_seed_v2_uvit_whisper_base_f0_44k_bigvgan_pruned_ft_ema.pth"` |
| `pretrained_encoder` | Path to pretrained encoder | `""` |
| `load_only_params` | Whether to load only model parameters | `False` |

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml:1-12]()

### Preprocessing Parameters

The `preprocess_params` section defines audio preprocessing settings:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `sr` | Sampling rate of audio | `44100` |
| `spect_params.n_fft` | FFT size | `2048` |
| `spect_params.win_length` | Window length for STFT | `2048` |
| `spect_params.hop_length` | Hop length for STFT | `512` |
| `spect_params.n_mels` | Number of mel bands | `128` |
| `spect_params.fmin` | Minimum frequency | `0` |
| `spect_params.fmax` | Maximum frequency | `"None"` or specific value |

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml:14-22]()

### Model Parameters

The `model_params` section includes configurations for all model components:

#### General Model Parameters

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `dit_type` | Type of Diffusion Transformer | `"DiT"` or `"uDiT"` |
| `reg_loss_type` | Regression loss type | `"l1"` or `"l2"` |
| `diffusion_type` | Type of diffusion process | `"flow"` |

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml:24-27](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml:24-27]()

#### Component-Specific Parameters

The model architecture includes several components, each with its own configuration section:

1. **Speech Tokenizer**: Configures the encoder for content extraction
   ```yaml
   speech_tokenizer:
     type: 'whisper'  # or 'xlsr'
     name: "openai/whisper-small"
   ```

2. **Style Encoder**: Configures the style/timbre extraction
   ```yaml
   style_encoder:
     dim: 192
     campplus_path: "campplus_cn_common.bin"
   ```

3. **Vocoder**: Configures audio synthesis
   ```yaml
   vocoder:
     type: "bigvgan"  # or "hifigan"
     name: "nvidia/bigvgan_v2_22khz_80band_256x"
   ```

4. **Length Regulator**: Controls temporal alignment
   ```yaml
   length_regulator:
     channels: 512
     is_discrete: false
     in_channels: 768
     content_codebook_size: 2048
     sampling_ratios: [1, 1, 1, 1]
     vector_quantize: false
     n_codebooks: 1
     quantizer_dropout: 0.0
     f0_condition: false
     n_f0_bins: 512
   ```

5. **DiT (Diffusion Transformer)**: Core diffusion model configuration
   ```yaml
   DiT:
     hidden_dim: 512
     num_heads: 8
     depth: 13
     class_dropout_prob: 0.1
     block_size: 8192
     in_channels: 80
     style_condition: true
     final_layer_type: 'wavenet'
     target: 'mel'
     content_dim: 512
     content_codebook_size: 1024
     content_type: 'discrete'
     f0_condition: false
     n_f0_bins: 512
     content_codebooks: 1
     is_causal: false
     long_skip_connection: true
     zero_prompt_speech_token: false
     time_as_token: false
     style_as_token: false
     uvit_skip_connection: true
     add_resblock_in_transformer: false
   ```

6. **WaveNet**: Optional decoder configuration
   ```yaml
   wavenet:
     hidden_dim: 512
     num_layers: 8
     kernel_size: 5
     dilation_rate: 1
     p_dropout: 0.2
     style_condition: true
   ```

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml:28-86](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml:28-86](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml:28-79]()

### Loss Parameters

The `loss_params` section configures the training loss function:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `base_lr` | Base learning rate | `0.0001` |
| `lambda_mel` | Weight for mel-spectrogram loss | `45` |
| `lambda_kl` | Weight for KL divergence loss | `1.0` |

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml:95-97](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml:88-90]()

## Configuration Presets and Their Differences

Seed-VC provides several configuration presets tailored for different use cases. The following diagram illustrates the key differences between model configuration presets:

```mermaid
graph TD
    subgraph "Configuration Presets"
        direction TB
        
        subgraph "config_dit_mel_seed_uvit_whisper_base_f0_44k.yml"
            WB["WhisperBase+F0"]
            WB_SR["SR: 44.1kHz"]
            WB_Mel["n_mels: 128"]
            WB_DiT["DiT depth: 17<br/>hidden_dim: 768<br/>num_heads: 12"]
            WB_Vocoder["Vocoder: BigVGAN"]
        end
        
        subgraph "config_dit_mel_seed_uvit_whisper_small_wavenet.yml"
            WS["WhisperSmall+WaveNet"]
            WS_SR["SR: 22.05kHz"]
            WS_Mel["n_mels: 80"]
            WS_DiT["DiT depth: 13<br/>hidden_dim: 512<br/>num_heads: 8"]
            WS_Final["final_layer_type: 'wavenet'"]
            WS_Vocoder["Vocoder: BigVGAN"]
        end
        
        subgraph "config_dit_mel_seed_uvit_xlsr_tiny.yml"
            XT["XLSR Tiny"]
            XT_SR["SR: 22.05kHz"]
            XT_Mel["n_mels: 80"]
            XT_DiT["DiT depth: 9<br/>hidden_dim: 384<br/>num_heads: 6"]
            XT_Tokens["time_as_token: true<br/>style_as_token: true"]
            XT_Vocoder["Vocoder: HiFiGAN"]
            XT_Diff["diffusion_type: 'flow'"]
        end
    end
```

The key differences between these presets include:

1. **Content Encoder**: 
   - Whisper base (44kHz preset)
   - Whisper small (22kHz preset with WaveNet)
   - XLSR tiny (XLSR preset)

2. **Sampling Rate**:
   - 44.1kHz (Whisper base preset)
   - 22.05kHz (Whisper small and XLSR presets)

3. **Model Size and Complexity**:
   - Largest: Whisper base preset (768 dims, 17 layers)
   - Medium: Whisper small with WaveNet (512 dims, 13 layers)
   - Smallest: XLSR tiny (384 dims, 9 layers)

4. **Architecture Variations**:
   - F0 conditioning (explicit pitch modeling)
   - WaveNet final layer
   - Flow-based diffusion

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml]()

## Runtime Configuration (JSON)

The system also uses a JSON-based runtime configuration file (`configs/config.json`) for real-time inference settings:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `reference_audio_path` | Path to reference voice audio | `"D:/FAcodec/test_waves/kobe_0.wav"` |
| `sg_hostapi` | Sound device host API | `"MME"` |
| `sg_wasapi_exclusive` | Whether to use WASAPI exclusive mode | `false` |
| `sg_input_device` | Input audio device name | `"麦克风 (Razer BlackShark V2 HS 2.4"` |
| `sg_output_device` | Output audio device name | `"扬声器 (Razer BlackShark V2 HS 2.4"` |
| `sr_type` | Source reconstruction type | `"sr_model"` |
| `diffusion_steps` | Number of diffusion steps for inference | `10.0` |
| `inference_cfg_rate` | Classifier-free guidance rate | `0.0` |
| `max_prompt_length` | Maximum prompt length in seconds | `3.0` |
| `block_time` | Length of audio processing block in seconds | `0.7` |
| `crossfade_length` | Crossfade length between blocks in seconds | `0.04` |
| `extra_time` | Extra buffer time in seconds | `0.5` |
| `extra_time_right` | Extra right buffer time in seconds | `0.02` |

Sources: [configs/config.json]()

## Relationship Between Configuration and Voice Conversion Pipeline

The following diagram illustrates how configuration parameters map to the voice conversion pipeline components:

```mermaid
flowchart TD
    subgraph "Voice Conversion Pipeline"
        direction LR
        
        Input["Input Audio"] --> ContentEncoder["Content Encoder"]
        Reference["Reference Audio"] --> StyleEncoder["Style Encoder"]
        ContentEncoder --> LengthReg["Length Regulator"]
        StyleEncoder --> DiT["Diffusion Transformer"]
        LengthReg --> DiT
        DiT --> Vocoder["Vocoder"]
        Vocoder --> Output["Output Audio"]
    end
    
    subgraph "Configuration Parameters"
        direction TB
        
        SpeechTokenizer["speech_tokenizer:
          type: 'whisper'/'xlsr'
          name: 'model name'"] --> ContentEncoder
        
        StyleEncoderConfig["style_encoder:
          dim: 192
          campplus_path: 'path'"] --> StyleEncoder
        
        LengthRegConfig["length_regulator:
          channels: 512
          f0_condition: true/false
          ..."] --> LengthReg
        
        DiTConfig["DiT:
          hidden_dim: 512
          num_heads: 8
          depth: 13
          ..."] --> DiT
        
        VocoderConfig["vocoder:
          type: 'bigvgan'/'hifigan'
          name: 'model name'"] --> Vocoder
    end
```

Sources: [configs/presets/config_dit_mel_seed_uvit_whisper_base_f0_44k.yml](), [configs/presets/config_dit_mel_seed_uvit_whisper_small_wavenet.yml](), [configs/presets/config_dit_mel_seed_uvit_xlsr_tiny.yml]()

## Best Practices for Configuration Modification

When modifying configuration files, consider the following best practices:

1. **Model Consistency**: Ensure all component configurations are compatible (e.g., dimensions match between components)
2. **Hardware Limitations**: Adjust model size parameters (`hidden_dim`, `depth`, `num_heads`) based on available GPU memory
3. **Audio Quality**: Higher sampling rates (`sr`) and more mel bands (`n_mels`) generally result in better audio quality
4. **Training Stability**: Start with lower learning rates (`base_lr`) for more stable training
5. **Inference Performance**: For real-time applications, reduce `diffusion_steps` to improve latency

For training or fine-tuning models using these configurations, refer to [Training Process](#5.2).

---

# Page: F0 Extraction with RMVPE

# F0 Extraction with RMVPE

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [conda-nix-vc-py310.yaml](conda-nix-vc-py310.yaml)
- [configs/hifigan.yml](configs/hifigan.yml)
- [modules/rmvpe.py](modules/rmvpe.py)

</details>



This technical documentation explains how Seed-VC extracts the fundamental frequency (F0) from audio signals using the Robust Model for Voice Pitch Extraction (RMVPE). F0 is a critical feature for voice conversion as it captures the pitch characteristics of a voice. Accurate F0 extraction is essential for maintaining naturalness and expressiveness in the converted voice.

## What is F0?

F0, or the fundamental frequency, is the lowest frequency of a periodic waveform. In speech processing, F0 represents the pitch of the voice - the rate at which vocal cords vibrate during speech. It's measured in Hertz (Hz) and typically ranges from 80-180 Hz for male voices and 160-255 Hz for female voices.

In voice conversion systems, F0 information is used to:
- Maintain the intonation pattern of the source speech
- Apply the pitch characteristics of the target speaker
- Ensure the converted speech sounds natural and expressive

Sources: [modules/rmvpe.py]()

## RMVPE Architecture Overview

RMVPE (Robust Model for Voice Pitch Extraction) is a neural network-based approach for extracting F0 from audio signals. It offers more accurate and robust F0 extraction compared to traditional methods, especially in challenging acoustic conditions.

```mermaid
flowchart TB
    subgraph "RMVPE Architecture"
        Audio["Audio Input"] --> MelExtractor["MelSpectrogram Extraction"]
        MelExtractor --> DeepUnet["DeepUnet"]
        DeepUnet --> CNN["CNN Layer"]
        CNN --> BiGRU["BiGRU"]
        BiGRU --> Linear["Linear Layer"]
        Linear --> SigmoidOutput["Sigmoid (0-1 Probabilities)"]
        SigmoidOutput --> Decoder["F0 Decoder"]
        Decoder --> F0["F0 Output"]
    end
```

The RMVPE model consists of:
1. **Mel Spectrogram Extractor**: Converts audio to mel spectrograms
2. **DeepUnet**: A U-Net architecture for feature extraction
3. **CNN Layer**: Further processes the features
4. **BiGRU**: Captures temporal relationships
5. **Linear + Sigmoid Layer**: Produces probability distributions
6. **F0 Decoder**: Converts probabilities to F0 values

Sources: [modules/rmvpe.py:483-637](), [modules/rmvpe.py:361-400]()

## Detailed Architecture Components

### 1. MelSpectrogram Extractor

The MelSpectrogram class handles the conversion of raw audio waveforms to mel spectrograms, which serve as input features for the F0 extraction model.

```mermaid
flowchart LR
    subgraph "MelSpectrogram Extraction"
        Audio["Audio Signal"] --> STFT["Short-Time Fourier Transform"]
        STFT --> Magnitude["Magnitude Spectrum"]
        Magnitude --> MelFilters["Mel Filter Banks"]
        MelFilters --> LogMel["Log-Mel Spectrogram"]
    end
```

Key parameters:
- Sampling rate: 16000 Hz
- FFT size: 1024
- Hop length: 160
- Number of mel bands: 128
- Frequency range: 30 Hz to 8000 Hz

Sources: [modules/rmvpe.py:406-480](), [modules/rmvpe.py:498-499]()

### 2. DeepUnet Architecture

The DeepUnet is the core feature extractor in the RMVPE model, consisting of an encoder, intermediate layers, and a decoder with skip connections.

```mermaid
flowchart TB
    subgraph "DeepUnet Architecture"
        Input["Input Mel Spectrogram"] --> Encoder["Encoder"]
        Encoder -->|"Feature Maps"| Intermediate["Intermediate Layers"]
        Encoder -->|"Skip Connections"| Decoder["Decoder"]
        Intermediate --> Decoder
        Decoder --> Output["Output Features"]
    end
```

Each component is built from residual blocks:

```mermaid
flowchart LR
    subgraph "Residual Block Structure"
        Input["Input"] --> Conv1["Conv2D"]
        Conv1 --> BN1["BatchNorm2D"]
        BN1 --> ReLU1["ReLU"]
        ReLU1 --> Conv2["Conv2D"]
        Conv2 --> BN2["BatchNorm2D"]
        BN2 --> ReLU2["ReLU"]
        Input --> Shortcut["Optional Shortcut"]
        ReLU2 --> Add(("+"))
        Shortcut --> Add
        Add --> Output["Output"]
    end
```

Sources: [modules/rmvpe.py:165-198](), [modules/rmvpe.py:330-358]()

### 3. E2E Network

The E2E (End-to-End) network combines the DeepUnet with additional layers to produce the final F0 predictions:

```mermaid
flowchart LR
    subgraph "E2E Network"
        Input["Input: Mel Spectrogram"] --> DeepUnet["DeepUnet"]
        DeepUnet --> CNN["CNN (3×3, 3 channels)"]
        CNN --> BiGRU["BiGRU (512 units)"]
        BiGRU --> Linear["Linear (512→360)"]
        Linear --> Dropout["Dropout (0.25)"]
        Dropout --> Sigmoid["Sigmoid"]
        Sigmoid --> Output["Output: 360 Probability Values"]
    end
```

The output is a 360-dimensional vector representing probabilities across a range of possible F0 values.

Sources: [modules/rmvpe.py:361-400]()

## F0 Extraction Workflow

The complete F0 extraction process in Seed-VC involves the following steps:

```mermaid
flowchart TB
    subgraph "F0 Extraction Workflow"
        AudioInput["Audio Input"] --> Preprocessing["Preprocessing"]
        Preprocessing --> MelExtractor["MelSpectrogram Extraction"]
        MelExtractor --> E2EModel["E2E Model Inference"]
        E2EModel --> F0Decoder["F0 Decoder"]
        F0Decoder --> F0Output["F0 Output"]
    end
```

1. **Preprocessing**: Convert audio to the proper format and sample rate
2. **MelSpectrogram Extraction**: Transform audio to mel spectrograms
3. **Model Inference**: Pass mel spectrograms through the E2E model
4. **F0 Decoding**: Convert model outputs to F0 values using local average cents

Sources: [modules/rmvpe.py:554-580](), [modules/rmvpe.py:581-611]()

## RMVPE Implementation Details

### Initialization

The RMVPE class is initialized with:
- Model path: Path to the pre-trained RMVPE model
- is_half: Boolean flag for half-precision (FP16) computation
- device: Target device (CUDA, MPS, or CPU)
- use_jit: Flag for JIT compilation

```python
rmvpe = RMVPE(model_path, is_half, device)
```

Sources: [modules/rmvpe.py:483-528]()

### F0 Inference

The main inference method is `infer_from_audio`, which processes a single audio sample:

```mermaid
flowchart LR
    subgraph "infer_from_audio Method"
        Audio["Audio Input"] --> MelExtraction["mel_extractor()"]
        MelExtraction --> Mel2Hidden["mel2hidden()"]
        Mel2Hidden --> Decode["decode()"]
        Decode --> F0["F0 Output"]
    end
```

For batch processing, there's also `infer_from_audio_batch`:

```mermaid
flowchart LR
    subgraph "infer_from_audio_batch Method"
        Audios["Batch of Audio Inputs"] --> MelExtraction["mel_extractor()"]
        MelExtraction --> Mel2Hidden["mel2hidden()"]
        Mel2Hidden --> BatchDecode["Batch decode()"]
        BatchDecode --> F0s["Batch of F0 Outputs"]
    end
```

Sources: [modules/rmvpe.py:554-611]()

### F0 Decoding

The decoding process converts the model output (hidden representations) to F0 values:

```mermaid
flowchart LR
    subgraph "F0 Decoding Process"
        Hidden["Model Hidden Output"] --> LocalAvgCents["to_local_average_cents()"]
        LocalAvgCents --> CentsToPitch["Convert Cents to Pitch"]
        CentsToPitch --> ZeroUnvoiced["Zero Out Unvoiced Frames"]
        ZeroUnvoiced --> F0["F0 Values"]
    end
```

The model outputs probabilities across 360 cents values, which are then converted to a single F0 value per frame using a weighted average approach. A threshold is applied to set unvoiced frames to zero.

Sources: [modules/rmvpe.py:547-552](), [modules/rmvpe.py:613-637]()

## Integration with Seed-VC

In the Seed-VC system, RMVPE is used for F0 extraction in both V1 and V2 models. The extracted F0 can be:

1. Used directly in the voice conversion process
2. Modified for pitch shifting
3. Used as a conditioning signal for the vocoder

```mermaid
flowchart TB
    subgraph "RMVPE in Seed-VC Pipeline"
        SourceAudio["Source Audio"] --> RMVPE["RMVPE F0 Extraction"]
        TargetAudio["Reference Audio"] --> RMVPE
        RMVPE -->|"Source F0"| F0Processing["F0 Processing<br>(Optional Pitch Shift)"]
        F0Processing --> VoiceConversion["Voice Conversion Model<br>(DiT/CFM)"]
        VoiceConversion --> Vocoder["Vocoder<br>(HIFT/BigVGAN)"]
        Vocoder --> ConvertedAudio["Converted Audio"]
    end
```

The F0 information helps the voice conversion models maintain the intonation pattern from the source speech while adopting the voice characteristics of the target speaker.

Sources: [modules/rmvpe.py:554-580]()

## Performance Considerations

RMVPE offers several advantages for F0 extraction:

1. **Robustness**: Works well even in noisy conditions or with low-quality audio
2. **Accuracy**: Provides more accurate F0 contours compared to traditional methods
3. **Device Optimization**: Supports CPU, CUDA, and MPS (Apple Silicon) devices
4. **Batch Processing**: Can process multiple audio samples simultaneously

However, it also has some considerations:

1. **Computational Cost**: More computationally intensive than traditional methods
2. **Memory Usage**: The deep neural network requires significant memory
3. **Latency**: May introduce latency in real-time applications

For optimal performance, the model can be run in half-precision (FP16) mode on compatible GPUs.

Sources: [modules/rmvpe.py:483-496]()

## Technical Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| Sample Rate | 16000 Hz | Input audio sample rate |
| FFT Size | 1024 | FFT window size for spectrogram |
| Hop Length | 160 | Frame shift for spectrogram |
| Mel Bands | 128 | Number of mel frequency bands |
| Min Frequency | 30 Hz | Minimum frequency for mel filterbank |
| Max Frequency | 8000 Hz | Maximum frequency for mel filterbank |
| F0 Min | ~20 Hz | Minimum detectable F0 |
| F0 Max | ~1000 Hz | Maximum detectable F0 |
| Threshold | 0.03 | Default voicing threshold |

Sources: [modules/rmvpe.py:498-499](), [modules/rmvpe.py:526-527]()

## Summary

RMVPE is a robust neural network-based F0 extraction method that provides high-quality pitch information for the Seed-VC voice conversion system. It processes audio through a multi-stage pipeline including mel spectrogram extraction, deep feature extraction with a U-Net architecture, and F0 decoding. The extracted F0 information is crucial for maintaining natural intonation patterns in the converted voice output.