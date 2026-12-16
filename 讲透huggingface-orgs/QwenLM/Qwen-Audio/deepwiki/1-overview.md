<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/logo.png](assets/logo.png)

</details>



This document provides a comprehensive introduction to Qwen-Audio, a large audio language model (LALM) developed by Alibaba Cloud. It explains the system architecture, model hierarchy, processing pipeline, and key capabilities of the Qwen-Audio repository.

For detailed usage instructions, see [Usage Guide](#5). For specific model details, see [Models](#3).

## System Purpose and Capabilities

Qwen-Audio is a universal audio understanding system that can process various types of audio inputs (including human speech, natural sounds, music, and songs) along with text, and generate meaningful text outputs. The system is designed to handle over 30 different audio-related tasks through a multi-task learning framework.

Key capabilities include:

- **Multi-modal Input Processing**: Accepts audio files and text as inputs
- **Multi-task Audio Understanding**: Supports tasks like speech recognition, translation, captioning, and classification
- **Conversational Abilities**: Qwen-Audio-Chat supports multi-turn dialogue with audio context
- **Multiple Languages**: Supports processing and generation in multiple languages
- **Timestamp Recognition**: Can identify specific segments within audio files

Sources: [README.md:31-36](), [README_CN.md:30-36]()

## System Architecture

The Qwen-Audio system consists of several key components that work together to process audio inputs and generate text outputs. Below is a diagram illustrating the high-level architecture:

```mermaid
graph TD
    subgraph "Foundation Models"
        W["Whisper-large-v2 Audio Encoder"] 
        Q["Qwen-7B LLM"]
    end

    subgraph "Qwen-Audio Models"
        QA["Qwen-Audio Base Model"]
        QAC["Qwen-Audio-Chat Model"]
    end

    I["Audio/Text Inputs"] --> QA
    W --> QA
    Q --> QA
    QA --> QAC
    QA --> O["Text Outputs"]
    QAC --> OC["Conversational Responses"]
```

Sources: [README.md:45-48](), [README_CN.md:44-46]()

## Model Hierarchy

Qwen-Audio includes two main models with different capabilities:

1. **Qwen-Audio**: A base model initialized with Qwen-7B as the language model component and Whisper-large-v2 as the audio encoder. It serves as a foundation model for audio understanding tasks.

2. **Qwen-Audio-Chat**: Built on top of Qwen-Audio, fine-tuned with instruction alignment techniques to enable conversational abilities. It supports more flexible interactions including multi-turn dialogues.

```mermaid
flowchart TD
    W["Whisper-large-v2\nAudio Encoder"] --> QA["Qwen-Audio"]
    Q["Qwen-7B\nLanguage Model"] --> QA
    QA --> QAC["Qwen-Audio-Chat"]
    
    subgraph "Base Capabilities"
        ASR["Speech Recognition"]
        TR["Translation"]
        CAP["Captioning"]
        CLS["Classification"]
    end
    
    subgraph "Chat Capabilities"
        CONV["Conversational\nAbilities"]
        MULTI["Multi-turn\nDialogue"]
        TOOL["External Tool\nUsage"]
    end
    
    QA --- ASR
    QA --- TR
    QA --- CAP
    QA --- CLS
    
    QAC --- CONV
    QAC --- MULTI
    QAC --- TOOL
```

Sources: [README.md:45-48](), [README_CN.md:44-46]()

## Processing Pipeline

The following diagram illustrates how audio inputs are processed through the Qwen-Audio system:

```mermaid
flowchart LR
    AI["Audio Input"] --> AE["Audio Encoder\n(Whisper-large-v2)"]
    AE --> EAR["Encoded Audio\nRepresentation"]
    EAR --> LM["Language Model\n(Qwen-7B)"]
    TI["Text Input\n(Optional)"] --> LM
    LM --> TO["Text Output"]
```

The processing pipeline consists of several key steps:

1. **Audio Encoding**: Raw audio inputs are processed by the Audio Encoder (based on Whisper-large-v2)
2. **Representation Generation**: The encoder produces a high-dimensional representation of the audio
3. **Language Processing**: The encoded audio representation, along with any text input, is fed into the language model
4. **Text Generation**: The language model generates the appropriate textual output based on the task

Sources: [README.md:45-48](), [README_CN.md:44-46]()

## Multi-task Learning Framework

Qwen-Audio employs a multi-task learning framework to handle various audio tasks while minimizing interference between different task types. This approach enables the model to share knowledge across similar tasks while maintaining task-specific capabilities.

```mermaid
graph TD
    AI["Audio Input"] --> AE["Audio Encoder"]
    AE --> MTF["Multi-task Framework"]
    
    subgraph "Speech Tasks"
        ASR["Automatic Speech\nRecognition"]
        STT["Speech-to-Text\nTranslation"]
        SER["Speech Emotion\nRecognition"]
        TS["Timestamp\nRecognition"]
    end
    
    subgraph "Environmental Sound Tasks"
        ASC["Acoustic Scene\nClassification"]
        AC["Audio\nCaptioning"]
        AQA["Audio Question\n& Answer"]
    end
    
    subgraph "Music Tasks"
        MNA["Music Note\nAnalysis"]
        VSC["Vocal Sound\nClassification"]
    end
    
    MTF --> ASR
    MTF --> STT
    MTF --> SER
    MTF --> TS
    MTF --> ASC
    MTF --> AC
    MTF --> AQA
    MTF --> MNA
    MTF --> VSC
```

The multi-task framework supports over 30 different audio tasks, including:

- **Speech Processing**: Recognition, translation, emotion detection
- **Sound Understanding**: Scene classification, captioning, question answering
- **Music Analysis**: Note analysis, vocal sound classification

Sources: [README.md:33-35](), [README_CN.md:32-33]()

## Model Performance

Qwen-Audio has achieved state-of-the-art performance on several benchmarks across various audio understanding tasks:

| Task Category | Dataset | Model Performance |
|---------------|---------|-------------------|
| Speech Recognition | Aishell1 | SOTA with 1.3% WER |
| Speech Recognition | Librispeech | 2.0% WER on test-clean |
| Scene Classification | Cochlscene | SOTA with 79.5% accuracy |
| Audio Captioning | Clotho | SOTA on CIDER/SPICE metrics |
| Audio Classification | VocalSound | SOTA with 92.89% accuracy |
| Timestamp Recognition | Industrial Data | SOTA with 51.5ms AAC |

Sources: [README.md:57-463](), [README_CN.md:54-466]()

## Deployment and Integration

Qwen-Audio models can be accessed and deployed through multiple platforms:

```mermaid
flowchart TD
    QA["Qwen-Audio Models"] --> HF["HuggingFace\nRepository"]
    QA --> MS["ModelScope\nRepository"]
    
    HF --> TF["Transformers\nLibrary"]
    MS --> MSL["ModelScope\nLibrary"]
    
    TF --> API["Python API"]
    MSL --> API
    
    API --> WU["Web UI\nDemo"]
    API --> CA["Custom\nApplications"]
```

The system has the following deployment requirements:
- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- CUDA 11.4+ (for GPU users)
- FFmpeg

Sources: [README.md:471-476](), [README_CN.md:476-481]()

## Code Structure

The repository is organized as follows:

- **Core Model Components**: Implementation of the Qwen-Audio model architecture
- **Demo Applications**: Web UI and examples for showcasing capabilities
- **Evaluation Scripts**: Benchmarking tools for assessing model performance
- **Documentation**: Usage guides, tutorials, and API references

For detailed implementation and usage examples, see the [Usage Guide](#5) and [Tutorial](#6) sections.

Sources: [README.md:478-641](), [README_CN.md:482-653]()

---

