<!-- source: DeepWiki mcp.deepwiki.com · repo Plachtaa/seed-vc · page 1 Overview · fetched 2026-12-09 -->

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

