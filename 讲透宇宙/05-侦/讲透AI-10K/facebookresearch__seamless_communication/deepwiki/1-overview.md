<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/seamless_communication · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [Seamless_Tutorial.ipynb](Seamless_Tutorial.ipynb)
- [setup.py](setup.py)
- [src/seamless_communication/cards/conformer_shaw.yaml](src/seamless_communication/cards/conformer_shaw.yaml)
- [src/seamless_communication/cli/m4t/finetune/dataset.py](src/seamless_communication/cli/m4t/finetune/dataset.py)
- [src/seamless_communication/inference/README.md](src/seamless_communication/inference/README.md)

</details>



This document provides a technical introduction to the Seamless Communication project, a family of AI models designed for multilingual and multimodal translation. It covers the core architecture, available models, and supported translation tasks. For specific usage guides, see [Usage Guides](#3), and for detailed model architecture descriptions, see [Model Architecture](#2).

## Seamless Communication Model Family

Seamless Communication comprises a family of models for multilingual and multimodal translation:

```mermaid
graph TD
    A["Seamless Communication"] --> B["SeamlessM4T"]
    A --> C["SeamlessExpressive"]
    A --> D["SeamlessStreaming"]
    A --> E["W2v-BERT 2.0 Speech Encoder"]
    
    B --> B1["v2-Large"]
    B --> B2["v1-Large"]
    B --> B3["v1-Medium"]
    B --> B4["v1-Small"]
    
    C --> H["Prosody Preservation"]
    D --> I["Real-time Translation"]
    
    B1 -.-> F["UnitY2 Architecture"]
    B2 -.-> G["UnitY Architecture"]
    B3 -.-> G
    B4 -.-> G
    
    E -.-> J["Used by all models"]
```

Sources: [README.md:3-4](), [README.md:28-40](), [README.md:45-61]()

- **SeamlessM4T**: The foundational Massively Multilingual and Multimodal Machine Translation model
- **SeamlessExpressive**: Extends translation capabilities to preserve prosody and voice style
- **SeamlessStreaming**: Enables real-time/simultaneous translation
- **Seamless**: A unified model combining expressive and streaming capabilities

## Core Capabilities

The Seamless Communication models support the following translation tasks:

```mermaid
graph LR
    subgraph "Input Modalities"
        Speech["Speech Input"]
        Text["Text Input"]
    end
    
    subgraph "Tasks"
        S2ST["Speech-to-Speech Translation"]
        S2TT["Speech-to-Text Translation"]
        T2ST["Text-to-Speech Translation"]
        T2TT["Text-to-Text Translation"]
        ASR["Automatic Speech Recognition"]
    end
    
    subgraph "Output Modalities"
        OutputSpeech["Speech Output"]
        OutputText["Text Output"]
    end
    
    Speech --> S2ST
    Speech --> S2TT
    Speech --> ASR
    Text --> T2ST
    Text --> T2TT
    
    S2ST --> OutputSpeech
    T2ST --> OutputSpeech
    S2TT --> OutputText
    T2TT --> OutputText
    ASR --> OutputText
```

Sources: [README.md:31-37](), [README.md:56-60]()

The models can handle approximately 100 languages for both text and speech modalities.

## Technical Architecture

The Seamless Communication system is built around several key components that work together to enable multilingual and multimodal translation:

```mermaid
graph TD
    subgraph "Front-end Processing"
        AudioPrep["Audio Preprocessing"]
        AudioPrep --> Denoise["Demucs Denoising"]
        AudioPrep --> Segment["Silero VAD Segmentation"]
        AudioPrep --> Features["Filter Bank Feature Extraction"]
        TextPrep["Text Preprocessing"]
    end
    
    subgraph "Core Models"
        SpeechEnc["W2v-BERT 2.0 Speech Encoder"]
        TextEnc["Text Encoder"]
        TextDec["Text Decoder"]
        UnitDec["Unit Decoder"]
        Vocoder["Neural Vocoder"]
    end
    
    subgraph "Model Variants"
        M4T["SeamlessM4T Models"]
        Express["SeamlessExpressive"]
        Stream["SeamlessStreaming"]
    end
    
    Features --> SpeechEnc
    TextPrep --> TextEnc
    SpeechEnc --> TextDec
    TextEnc --> TextDec
    SpeechEnc --> UnitDec
    TextEnc --> UnitDec
    TextDec --> |"For Text Output"| OutputText["Text Output"]
    UnitDec --> |"Discrete Units"| Vocoder
    Vocoder --> OutputSpeech["Speech Output"]
```

Sources: [README.md:66-68](), [src/seamless_communication/inference/README.md:18-95]()

### Key Components

1. **W2v-BERT 2.0 Speech Encoder**: A Conformer-based encoder that processes speech input into representations
2. **UnitY/UnitY2 Architecture**: The backbone architecture for SeamlessM4T models
3. **Vocoder**: Converts discrete units to speech waveforms (different versions available)

## Available Models

The following models are available in the Seamless Communication family:

| Model Name | Version | Size | Architecture | Key Features |
|------------|---------|------|--------------|--------------|
| SeamlessM4T | v2-Large | 2.3B | UnitY2 | Latest model with improved quality and inference latency |
| SeamlessM4T | v1-Large | 2.3B | UnitY | Original large model |
| SeamlessM4T | v1-Medium | 1.2B | UnitY | Medium-sized model |
| SeamlessM4T | v1-Small | 281M | UnitY | On-device optimized model |
| SeamlessExpressive | - | - | - | Preserves prosody and voice style |
| SeamlessStreaming | - | 2.5B | - | Real-time translation with streaming capabilities |

Sources: [README.md:138-144](), [README.md:146-152](), [README.md:154-156]()

## Software Components and CLI Tools

The codebase includes several command-line interfaces for working with the models:

| CLI Command | Purpose |
|-------------|---------|
| `m4t_predict` | Run inference with SeamlessM4T models |
| `m4t_evaluate` | Evaluate model performance |
| `m4t_finetune` | Fine-tune SeamlessM4T models |
| `m4t_prepare_dataset` | Prepare datasets for fine-tuning |
| `m4t_audio_to_units` | Convert audio to discrete units |
| `expressivity_predict` | Run inference with SeamlessExpressive |
| `expressivity_evaluate` | Evaluate SeamlessExpressive |
| `streaming_evaluate` | Evaluate SeamlessStreaming |

Sources: [setup.py:36-47](), [README.md:89-99](), [README.md:109-112]()

## Integration with External Libraries

Seamless Communication depends on several key libraries developed by Meta:

1. **fairseq2**: Provides sequence modeling components for machine translation and other tasks
2. **SONAR and BLASER 2.0**: Tools for multilingual and multimodal sentence embeddings and evaluation
3. **stopes**: Tools for mining training datasets for translation models
4. **SimulEval**: Library for evaluating simultaneous translation models

Sources: [README.md:258-273]()

## Audio Processing Features

The system includes sophisticated audio preprocessing capabilities:

1. **Denoising with Demucs**: Removes noise from input audio
2. **Segmentation with Silero VAD**: Segments long audio recordings based on voice activity detection
3. **Filter Bank Feature Extraction**: Converts waveforms to features suitable for the models

Sources: [src/seamless_communication/inference/README.md:18-95]()

---

