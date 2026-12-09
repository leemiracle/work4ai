<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Project/Retrieval-based-Voice-Conversion-WebUI · page 1 Overview · fetched 2026-12-09 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)
- [infer-web.py](infer-web.py)

</details>



This document provides a comprehensive overview of the Retrieval-based Voice Conversion WebUI (RVC), an open-source framework for converting the voice characteristics of one speaker to another while preserving speech content. This page explains the system's purpose, architecture, key components, and workflows.

For detailed installation instructions, see [Installation and Setup](#1.1). For hardware requirements, see [System Requirements](#1.2).

## Purpose and Key Features

RVC is designed to provide a user-friendly interface for voice conversion tasks, with the following key capabilities:

- **Retrieval-based approach**: Uses top1 retrieval to replace input source features with training set features to eliminate tone leakage
- **Efficient training**: Works effectively even on lower-end GPUs
- **Low data requirements**: Can be trained with relatively small datasets (≥10 minutes of low-noise speech recommended)
- **Model fusion**: Supports changing voice timbres by merging different models
- **Audio processing**: Includes UVR5 for vocal and instrumental separation
- **Advanced pitch extraction**: Incorporates multiple algorithms including RMVPE (Robust Maximum Value Pitch Extractor)
- **Cross-platform support**: Compatible with NVIDIA, AMD, and Intel graphics cards

Sources: [README.md:46-55](), [docs/en/README.en.md:50-59]()

## System Architecture

The following diagram illustrates the high-level architecture of the Retrieval-based Voice Conversion WebUI system:

```mermaid
flowchart TD
    User[User] --- WebUI["WebUI Interface (infer-web.py)"]
    User --- RealTimeGUI["Real-time GUI (gui_v1.py)"]
    
    WebUI --> Training["Training Pipeline"]
    WebUI --> Inference["Inference Pipeline"]
    WebUI --> UVR5["UVR5 Audio Source Separation"]
    WebUI --> ModelMgmt["Model Management"]

    RealTimeGUI --> RealtimeInference["Real-time Voice Conversion"]
    
    subgraph "Core Components"
        VCModule["VC Module (infer.modules.vc.modules)"]
        HubertModel["HuBERT Feature Extraction"]
        F0Extraction["F0/Pitch Extraction (pm/harvest/crepe/rmvpe)"]
        SynthModel["Neural Synthesizer"]
        IndexRetrieval["Feature Retrieval via FAISS Index"]
    end
    
    Training --> FeatureExtraction["Feature Extraction"]
    Training --> ModelTraining["Model Training"]
    Training --> IndexTraining["Index Training (FAISS)"]
    
    Inference --> VCModule
    RealtimeInference --> VCModule
    
    VCModule --> HubertModel
    VCModule --> F0Extraction
    VCModule --> SynthModel
    VCModule --> IndexRetrieval
    
    UVR5 --> MDXNetDereverb["MDXNet Dereverberation"]
    UVR5 --> AudioPre["Vocal/Instrument Separation"]
    
    ModelMgmt --> CkptMerge["Model Fusion"]
    ModelMgmt --> OnnxExport["ONNX Export"]
```

The system provides two user interfaces:
1. **Web interface** (`infer-web.py`): For voice conversion, training, model management, and audio processing
2. **Real-time GUI** (`gui_v1.py`): For low-latency real-time voice conversion

At its core, the system is built around the Voice Conversion (VC) module which orchestrates the conversion process by integrating feature extraction, pitch analysis, and neural synthesis.

Sources: [infer-web.py:1-54](), [infer-web.py:804-816]()

## Voice Conversion Process

The following diagram shows the voice conversion workflow, highlighting the data flow from input audio to converted output:

```mermaid
flowchart LR
    Input["Input Audio"] --> AudioProcessing["Audio Processing"]
    AudioProcessing --> HubertFeatures["HuBERT Feature Extraction"]
    Input --> F0Extraction["F0/Pitch Extraction"]
    
    F0Extraction --> PitchMethod{"F0 Method Selection"}
    PitchMethod -->|"pm"| Parselmouth["Parselmouth Algorithm"]
    PitchMethod -->|"harvest"| Harvest["PyWorld Harvest"]
    PitchMethod -->|"crepe"| Crepe["TorchCrepe"]
    PitchMethod -->|"rmvpe"| RMVPE["RMVPE Model"]
    
    Parselmouth & Harvest & Crepe & RMVPE --> F0Curve["F0/Pitch Curve"]
    
    HubertFeatures --> FeatureRetrieval["Feature Retrieval"]
    FeatureRetrieval --> FAISSIndex["FAISS Index Search (index_rate parameter)"]
    FAISSIndex --> RetrievedFeatures["Retrieved Features"]
    
    F0Curve --> PitchShift["Pitch Shifting (vc_transform parameter)"]
    PitchShift --> ModifiedF0["Modified F0"]
    
    RetrievedFeatures --> NeuralVocoder["Neural Vocoder"]
    ModifiedF0 --> NeuralVocoder
    
    NeuralVocoder --> ConvertedAudio["Converted Audio"]
    ConvertedAudio --> PostProcessing["Post-processing (rms_mix_rate, protect)"]
    PostProcessing --> FinalOutput["Final Output"]
```

The conversion process involves several key steps:
1. **Feature extraction**: Converting input audio to HuBERT features
2. **Pitch analysis**: Extracting and optionally shifting the fundamental frequency (F0)
3. **Feature retrieval**: Using the FAISS index to retrieve similar features from the training set
4. **Neural synthesis**: Generating the output audio with the target voice characteristics

The process is controlled by various parameters in the UI, including:
- `index_rate`: Controls how much of the retrieved features are used (0-1)
- `vc_transform`: Pitch shifting in semitones
- `f0method`: Pitch extraction algorithm (pm, harvest, crepe, rmvpe)
- `protect`: Protects consonants and breathing sounds (0-0.5)
- `rms_mix_rate`: Controls the mixing of input/output volume envelopes (0-1)

Sources: [infer-web.py:840-926](), [infer-web.py:948-967]()

## Training Pipeline

The training pipeline prepares data, extracts features, and trains models for voice conversion:

```mermaid
flowchart TD
    RawAudio["Raw Audio Data"] --> DataPreprocessing["Data Preprocessing"]
    DataPreprocessing --> AudioSlicing["Audio Slicing & Normalization"]
    AudioSlicing --> Resampling["Resampling (32k/40k/48k)"]
    
    Resampling --> FeatureExtraction["Feature Extraction"]
    FeatureExtraction --> HubertFeatures["HuBERT Features"]
    FeatureExtraction --> F0Extraction["F0 Extraction"]
    
    F0Extraction --> F0Method{"F0 Method Selection"}
    F0Method -->|"harvest"| I1["Harvest"]
    F0Method -->|"pm"| I2["Parselmouth"]
    F0Method -->|"crepe"| I3["Crepe"]
    F0Method -->|"rmvpe"| I4["RMVPE"]
    
    I1 & I2 & I3 & I4 --> F0Features["F0 Features"]
    
    HubertFeatures --> ModelTraining["Model Training"]
    F0Features --> ModelTraining
    
    ModelTraining --> Generator["Generator Network"]
    ModelTraining --> Discriminator["Discriminator Network"]
    
    Generator & Discriminator --> TrainedModel["Trained Model Checkpoint (.pth)"]
    
    HubertFeatures --> IndexTraining["Index Training"]
    IndexTraining --> FAISSIndex["FAISS Index (.index)"]
    
    TrainedModel --> ExtractSmallModel["Extract Small Model"]
    ExtractSmallModel --> DeployableModel["Deployable Model"]
```

The training process consists of these major steps:
1. **Data preprocessing**: Preparing audio data through slicing, normalization, and resampling
2. **Feature extraction**: Extracting HuBERT features and F0 information
3. **Model training**: Training the generator and discriminator networks
4. **Index training**: Creating a FAISS index for feature retrieval
5. **Model extraction**: Creating smaller deployable models from the trained checkpoints

The WebUI provides a one-click training option that automates the entire training pipeline from data preprocessing to index creation.

Sources: [infer-web.py:218-254](), [infer-web.py:449-615](), [infer-web.py:714-778]()

## Hardware and Device Support

RVC supports multiple hardware platforms through different acceleration backends:

```mermaid
flowchart TD
    VCSystem["Retrieval-based Voice Conversion System"] --> HardwarePlatform{"Hardware Platform"}
    
    HardwarePlatform -->|"NVIDIA GPU"| CUDA["CUDA Acceleration"]
    HardwarePlatform -->|"AMD GPU"| AMDGPU["ROCm or DirectML"]
    HardwarePlatform -->|"Intel GPU"| IntelGPU["DirectML or IPEX"]
    HardwarePlatform -->|"CPU only"| CPU["CPU Fallback"]
    
    CUDA & AMDGPU & IntelGPU & CPU --> Functionality{"Functionality"}
    
    Functionality -->|"Training"| TrainingCapability["Full Training Support"]
    Functionality -->|"Inference"| InferenceCapability["Full Inference Support"]
    Functionality -->|"Real-time VC"| RealtimeCapability["Low-latency Voice Conversion"]
    
    CUDA --> TrainingCapability & InferenceCapability & RealtimeCapability
    AMDGPU --> TrainingCapability & InferenceCapability
    AMDGPU -.->|"Limited"| RealtimeCapability
    IntelGPU --> TrainingCapability & InferenceCapability
    IntelGPU -.->|"Limited"| RealtimeCapability
    CPU --> TrainingCapability & InferenceCapability
    CPU -.->|"Very Limited"| RealtimeCapability
```

The system detects available hardware and configures itself accordingly:
- **NVIDIA GPUs**: Full support via CUDA
- **AMD GPUs**: Support via ROCm (Linux) or DirectML (Windows)
- **Intel GPUs**: Support via DirectML or IPEX
- **CPU-only**: Fallback support with reduced performance

Different requirement files are provided for different hardware configurations:
- `requirements.txt`: For NVIDIA GPUs
- `requirements-dml.txt`: For AMD/Intel GPUs on Windows (DirectML)
- `requirements-amd.txt`: For AMD GPUs on Linux (ROCm)
- `requirements-ipex.txt`: For Intel Arc GPUs on Linux (IPEX)

Sources: [infer-web.py:57-120](), [README.md:59-98]()

## Key Components and Technologies

The table below summarizes the main components of the RVC system:

| Component | Description | Implementation |
|-----------|-------------|----------------|
| **Web Interface** | Primary user interface for all functions | Gradio-based UI in `infer-web.py` |
| **Real-time GUI** | Low-latency interface for real-time conversion | PySimpleGUI-based UI in `gui_v1.py` |
| **HuBERT Encoder** | Extracts semantic features from audio | Facebook's HuBERT model |
| **F0 Extractors** | Various algorithms for pitch extraction | RMVPE, Crepe, Parselmouth, Harvest |
| **Feature Retrieval** | Matches input features to training features | FAISS high-dimensional similarity search |
| **Neural Vocoder** | Synthesizes audio from features and F0 | Based on VITS and HIFI-GAN architectures |
| **UVR5** | Audio source separation | Separates vocals from instruments |
| **Model Management** | Tools for model fusion and export | `process_ckpt.py` functions |
| **Audio Processing** | Audio loading and format conversion | Uses librosa, soundfile, and FFmpeg |

The system consists of three main functional areas:
1. **Training**: Data preparation, feature extraction, model training, index creation
2. **Inference**: Voice conversion processing for pre-recorded audio
3. **Real-time**: Low-latency voice conversion for live applications

Sources: [infer-web.py:8-32](), [README.md:198-209]()

## Internationalization Support

RVC includes comprehensive internationalization (i18n) support managed by the `I18nAuto` class:

```mermaid
flowchart TD
    Config["Config"] --> I18nAuto["I18nAuto Class"]
    I18nAuto --> LanguageDetection["Language Detection"]
    LanguageDetection --> SystemLocale["System Locale"]
    
    I18nAuto --> TranslationStorage["Translation Storage"]
    TranslationStorage --> EnglishDefault["English (Default)"]
    TranslationStorage --> ChineseSimplified["Chinese Simplified"]
    TranslationStorage --> Japanese["Japanese"]
    TranslationStorage --> Korean["Korean"]
    TranslationStorage --> OtherLanguages["Other Languages..."]
    
    I18nAuto --> UIElements["UI Text Elements"]
    UIElements --> ButtonLabels["Button Labels"]
    UIElements --> FormLabels["Form Labels"]
    UIElements --> Notifications["Notifications"]
    UIElements --> Messages["Messages"]
```

The system automatically detects the user's language based on system locale and displays the interface in the appropriate language. English is used as the fallback when a translation is not available.

Sources: [infer-web.py:16](), [infer-web.py:65-66]()

## Conclusion

The Retrieval-based Voice Conversion WebUI is a comprehensive framework for voice conversion that combines advanced machine learning techniques with a user-friendly interface. Its modular architecture enables flexible deployment across different hardware platforms, and the retrieval-based approach provides high-quality voice conversion with minimal data requirements.

The system continues to evolve with ongoing improvements to the core algorithms, interface usability, and hardware support. For more detailed information on specific components or functionalities, please refer to the other sections of this wiki.

Sources: [README.md:21-26](), [docs/en/README.en.md:44-48]()

---

