# Page: Overview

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

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/framework.png](assets/framework.png)

</details>



This document describes the technical architecture of the Qwen-Audio models, focusing on the model components, integration approach, and the multi-task learning framework. For information about using the models for inference, see [Usage Guide](#5). For detailed model capabilities and benchmarks, see [Models](#3).

## 1. Overview

Qwen-Audio is a large-scale audio language model that processes various types of audio input (speech, environmental sounds, music) and generates text output. The model was designed to handle over 30 different audio understanding tasks through a unified architecture that combines a powerful audio encoder with a large language model (LLM).

```mermaid
graph TD
    subgraph "Qwen-Audio Architecture"
        A["Audio Encoder<br>(Whisper-large-v2)"] --> C["Integration Layer"]
        B["Language Model<br>(Qwen-7B)"] --> C
        C --> D["Qwen-Audio Model"]
        D --> E["Qwen-Audio-Chat<br>(Instruction Fine-tuned)"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:45-48](). [README_CN.md:44-46]()

## 2. Base Architecture Components

The Qwen-Audio architecture consists of two primary components connected through an integration layer:

### 2.1 Audio Encoder

The audio encoder is based on Whisper-large-v2 and converts audio signals into embeddings that can be processed by the language model.

Key characteristics:
- Pretrained on diverse audio datasets
- Capable of processing speech, environmental sounds, and music
- Extracts hierarchical audio features at different levels of abstraction
- Handles multi-language audio inputs

### 2.2 Language Model

The language model component is initialized from Qwen-7B and is responsible for understanding the audio embeddings and generating appropriate text responses.

Key characteristics:
- 7 billion parameter transformer-based language model
- Supports multiple languages
- Generates fluent and contextually appropriate text
- Handles both audio context and textual inputs in a unified way

### 2.3 Integration Approach

The integration between the audio encoder and language model is a critical aspect of the architecture that enables effective audio understanding.

```mermaid
flowchart LR
    subgraph "Audio Processing Pipeline"
        A["Audio Input"] --> B["Audio Encoder<br>(Whisper-large-v2)"]
        B --> C["Audio Embeddings"]
        C --> E["Integration Layer"]
        D["Text Input/Prompt"] --> E
        E --> F["Language Model<br>(Qwen-7B)"]
        F --> G["Text Output"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:31-37](), [README_CN.md:30-36]()

The integration process involves:
1. Audio input is processed by the Whisper-large-v2 encoder
2. The resulting audio embeddings are passed to an integration layer
3. The integration layer prepares these embeddings for the language model
4. Text inputs or prompts are combined with the audio representations
5. The Qwen-7B language model generates appropriate textual responses

## 3. Multi-Task Learning Framework

A key innovation in Qwen-Audio is its multi-task learning framework, which enables the model to handle over 30 different audio understanding tasks while mitigating interference between dissimilar tasks.

```mermaid
graph TD
    subgraph "Multi-Task Learning Framework"
        A["Audio Input"] --> B["Audio Encoder"]
        B --> C["Task-Specific Prompting"]
        C -->|"ASR Prompt"| D["Automatic Speech Recognition"]
        C -->|"Translation Prompt"| E["Speech Translation"]
        C -->|"Caption Prompt"| F["Audio Captioning"]
        C -->|"Classification Prompt"| G["Audio Classification"]
        C -->|"QA Prompt"| H["Audio Question Answering"]
        C -->|"Timestamp Prompt"| I["Word-level Timestamp Recognition"]
        C -->|"Other Task Prompts"| J["Other Audio Tasks"]
    end
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
    style J fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:33-35](), [README_CN.md:32-34]()

### 3.1 Task Types

The Qwen-Audio model supports a wide range of audio understanding tasks:

| Task Category | Specific Tasks | Examples |
|---------------|----------------|----------|
| Speech Processing | Automatic Speech Recognition (ASR), Speech Translation | Transcribing speech, Translating between languages |
| Audio Understanding | Audio Captioning, Sound Classification, Scene Recognition | Describing sounds, Identifying sound sources |
| Music Analysis | Music Note Analysis, Instrument Recognition | Identifying instruments, Analyzing musical attributes |
| Advanced Speech | Emotion Recognition, Speaker Identification | Detecting emotions in speech, Recognizing speakers |
| Temporal Analysis | Word-level Timestamp Recognition | Locating specific words in audio |
| Question Answering | Audio Question Answering | Answering questions about audio content |

Sources: [README.md:58-65](), [README_CN.md:57-66]()

### 3.2 Prompt-based Task Specification

The model uses specific prompts to indicate the desired task. For example, as shown in the code examples, for ASR tasks:

```
<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>
```

This prompt-based approach allows the model to understand which task it should perform on the given audio input.

Sources: [README.md:551-553](), [README_CN.md:561-563]()

## 4. Model Variants

### 4.1 Qwen-Audio Base Model

The base Qwen-Audio model is trained using the multi-task learning framework and provides fundamental audio understanding capabilities. It serves as the foundation for specialized versions.

Usage pattern:
```
query = f"<audio>{audio_url}</audio>{sp_prompt}"
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
```

Sources: [README.md:532-558](), [README_CN.md:542-568]()

### 4.2 Qwen-Audio-Chat Model

Qwen-Audio-Chat is built on top of the base Qwen-Audio model by applying instruction fine-tuning to enable conversational capabilities.

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "QwenAudioTokenizer"
    participant Model as "QwenAudioChatModel"
    
    User->>Tokenizer: from_list_format([audio, text])
    Note over Tokenizer: Process audio and tokenize input
    Tokenizer->>Model: Tokenized input
    Model->>Model: Generate response
    Model->>User: Text response + conversation history
    
    User->>Model: Follow-up question
    Note over Model: Uses previous conversation history
    Model->>User: Text response with context awareness
```

Sources: [README.md:499-527](), [README_CN.md:499-532]()

Key differences from the base model:
- Supports multi-turn dialogue through history tracking
- Enhanced ability to follow instructions and respond conversationally
- Implements a chat interface method for easier interaction

## 5. Input Processing and Tokenization

The Qwen-Audio models feature specialized tokenization and input processing to handle audio inputs:

### 5.1 Audio Processing Flow

```mermaid
flowchart LR
    A["Raw Audio Input"] --> B["process_audio()"]
    B --> C["Audio Feature Extraction"]
    C --> D["Audio Embeddings"]
    E["Text Input"] --> F["Tokenization"]
    D --> G["Combined Input Representation"]
    F --> G
    G --> H["Model Processing"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C fill:#f9f9f9,stroke:#333,stroke-width:2px
    style D fill:#f9f9f9,stroke:#333,stroke-width:2px
    style E fill:#f9f9f9,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:2px
    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
    style H fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [README.md:553-557](), [README_CN.md:563-567]()

The tokenizer includes a `process_audio()` method that:
1. Accepts either a local audio file path or URL
2. Processes the audio to extract features compatible with the model
3. Creates an `audio_info` object that is passed to the tokenizer and model

For the chat model, the `from_list_format()` method provides a convenient interface to combine audio and text inputs:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'}, 
    {'text': 'what does the person say?'},
])
```

Sources: [README.md:516-519](), [README_CN.md:520-523]()

## 6. Implementation Details

### 6.1 Precision Options

The model supports different precision formats to accommodate different hardware:

| Precision | Recommended Hardware | Notes |
|-----------|---------------------|-------|
| BF16 | A100, H100, RTX3060, RTX3070 | Optimized for newer GPUs |
| FP16 | V100, P100, T4 | Better for older GPU architectures |
| FP32 | CPU | Higher memory requirements (~32GB) |

Sources: [README.md:504-510](), [README_CN.md:507-513]()

### 6.2 Performance Optimization

The architecture is designed for efficient inference and includes:
- Support for model quantization
- Device mapping options for multi-GPU setups
- Memory optimization for handling long audio inputs

## 7. Application to Specific Tasks

The architecture's flexibility enables strong performance across various audio understanding tasks:

| Task | Model Component Interaction |
|------|----------------------------|
| Speech Recognition | Audio encoder extracts speech features → Language model generates transcript |
| Audio Captioning | Audio encoder identifies sounds → Language model generates descriptive caption |
| Timestamp Recognition | Audio encoder with temporal analysis → Language model indicates timestamps |
| Scene Classification | Audio encoder extracts acoustic scene features → Language model classifies |
| Music Analysis | Audio encoder identifies musical patterns → Language model describes attributes |

Sources: [README.md:70-462](), [README_CN.md:69-466]()

## Summary

The Qwen-Audio architecture combines a powerful audio encoder (Whisper-large-v2) with a large language model (Qwen-7B) through a sophisticated integration approach. The multi-task learning framework enables the model to handle diverse audio understanding tasks while promoting knowledge sharing and reducing interference. The architecture supports both the base Qwen-Audio model for fundamental audio understanding and the Qwen-Audio-Chat model for conversational interactions involving audio inputs.

---

# Page: Models

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This document provides an overview of the different models available in the Qwen-Audio family. It covers the high-level architecture, capabilities, and relationships between models. For detailed information about specific models, see [Qwen-Audio Base Model](#3.1) and [Qwen-Audio-Chat Model](#3.2). For installation and usage information, refer to the [Installation Guide](#4) and [Usage Guide](#5).

## Model Family Overview

Qwen-Audio offers two main models that form a hierarchical relationship:

1. **Qwen-Audio**: The base model that serves as a universal audio understanding model
2. **Qwen-Audio-Chat**: A conversational model built on top of Qwen-Audio through instruction fine-tuning

### Model Hierarchy

```mermaid
graph TD
    A["Qwen-7B"] --> C["Qwen-Audio"]
    B["Whisper-large-v2"] --> C
    C --> D["Qwen-Audio-Chat"]
    
    subgraph "Foundation Models"
        A["Qwen-7B"]
        B["Whisper-large-v2"]
    end
    
    subgraph "Qwen-Audio Models"
        C["Qwen-Audio"]
        D["Qwen-Audio-Chat"]
    end
```

Sources: [README.md:45-48](), [README_CN.md:44-46]()

## Model Components and Architecture

The Qwen-Audio models are built using a combination of pre-existing foundation models. The base architecture combines an audio encoder initialized from Whisper-large-v2 and a language model initialized from Qwen-7B.

### Audio Processing Pipeline

```mermaid
flowchart LR
    A["Audio Input"] --> B["Audio Encoder (Whisper-large-v2)"]
    B --> C["Encoded Audio Representation"]
    C --> D["Language Model (Qwen-7B)"]
    E["Text Input (Optional)"] --> D
    D --> F["Text Output"]
```

Sources: [README.md:31-37](), [README_CN.md:30-35]()

## Model Capabilities

Qwen-Audio models are designed to handle a wide range of audio understanding tasks through a multi-task learning framework.

### Multi-task Learning Framework

```mermaid
graph TD
    A["Input Audio"] --> B["Audio Encoder"]
    B --> C["Multi-task Learning Framework"]
    C --> D["ASR"]
    C --> E["Translation"]
    C --> F["Captioning"]
    C --> G["Classification"]
    C --> H["Q&A"]
    C --> I["Timestamp Recognition"]
    C --> J["Other Tasks..."]
```

Sources: [README.md:34-35](), [README_CN.md:33-34]()

### Supported Tasks

Qwen-Audio models can perform over 30 different audio tasks, including:

| Category | Tasks |
|----------|-------|
| **Speech Processing** | Automatic Speech Recognition (ASR), Speech Translation, Emotion Recognition, Timestamp Recognition |
| **Sound Understanding** | Scene Classification, Audio Captioning, Sound Event Detection |
| **Music Analysis** | Music Note Analysis, Instrument Recognition |
| **Interactive** | Audio Question & Answering, Conversational AI (Chat model) |

Sources: [README.md:57-464](), [README_CN.md:57-467]()

## Model Specifications

Both models share similar technical specifications but differ in their intended use cases:

| Feature | Qwen-Audio | Qwen-Audio-Chat |
|---------|------------|-----------------|
| **Base Architecture** | Qwen-7B + Whisper-large-v2 | Qwen-Audio |
| **Primary Use Case** | Multi-task audio understanding | Conversational AI assistant |
| **Conversational Ability** | Limited | Yes, with multi-turn support |
| **Hardware Requirements** | ~24GB GPU memory | ~24GB GPU memory |
| **Optimal Audio Length** | Under 30 seconds | Under 30 seconds |
| **Supported Precision** | BF16, FP16, FP32 | BF16, FP16, FP32 |

Sources: [README.md:475-514](), [README_CN.md:476-514]()

## Model Distribution and Integration

Qwen-Audio models are available through multiple channels and can be integrated into applications using popular ML frameworks.

### Distribution and Usage

```mermaid
graph TD
    subgraph "Model Distribution"
        A["Qwen-Audio Models"] --> B["Hugging Face Hub"]
        A --> C["ModelScope"]
    end
    
    subgraph "Framework Integration"
        B --> D["Transformers Library"]
        C --> E["ModelScope Library"]
    end
    
    subgraph "Application Interfaces"
        D --> F["Python API"]
        E --> F
        F --> G["Web UI Demo"]
        F --> H["Custom Applications"]
    end
```

Sources: [README.md:490-642](), [README_CN.md:490-641]()

## Performance Highlights

Qwen-Audio models have demonstrated strong performance across various benchmarks, achieving state-of-the-art results on several tasks.

| Dataset | Task | Performance |
|---------|------|-------------|
| Aishell1 | Speech Recognition | WER 1.3% (SOTA) |
| Librispeech | Speech Recognition | WER 2.0% (test-clean) |
| Cochlscene | Scene Classification | ACC 0.795 (SOTA) |
| ClothoAQA | Audio Question & Answer | ACC 0.579 |
| VocalSound | Vocal Classification | ACC 0.9289 (SOTA) |

Sources: [README.md:58-464](), [README_CN.md:58-467]()

## Use Case Recommendations

- **Qwen-Audio** is recommended for:
  - Research and development
  - Benchmark evaluations
  - Integration into custom audio processing pipelines

- **Qwen-Audio-Chat** is recommended for:
  - Interactive applications and assistants
  - Applications requiring multi-turn conversations
  - End-user facing applications

Sources: [README.md:31-37](), [README_CN.md:30-36](), [README.md:47-48](), [README_CN.md:46-47]()

For detailed information about model implementation, additional capabilities, and specific usage examples, please refer to the dedicated pages for each model: [Qwen-Audio Base Model](#3.1) and [Qwen-Audio-Chat Model](#3.2).

---

# Page: Qwen-Audio Base Model

# Qwen-Audio Base Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



## Overview

Qwen-Audio Base Model is the foundational large audio language model in the Qwen-Audio series. It serves as a universal audio understanding model capable of processing multiple types of audio inputs (speech, natural sounds, music, and singing) and generating text outputs. The base model underpins the more specialized Qwen-Audio-Chat model (for details on the chat version, see [Qwen-Audio-Chat Model](#3.2)).

This page documents the architecture, capabilities, and technical specifications of the base model, focusing on its core components and performance characteristics.

Sources: [README.md:45-46](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:44-46](https://github.com/QwenLM/Qwen-Audio)

## Model Architecture

The Qwen-Audio Base Model combines two foundational models to create a powerful audio language model:

1. **Language Model**: Initialized from Qwen-7B, a large-scale language model.
2. **Audio Encoder**: Initialized from Whisper-large-v2, a state-of-the-art audio processing model.

These components are integrated into a unified architecture that processes audio inputs and generates textual outputs.

```mermaid
flowchart LR
    subgraph "Qwen-Audio Base Model"
        subgraph "Audio Encoder"
            A["Whisper-large-v2"]
        end
        
        subgraph "Language Model"
            B["Qwen-7B"]
        end
        
        C["Audio Input"] --> A
        A --> D["Audio Embeddings"]
        D --> B
        E["Text Input (Optional)"] --> B
        B --> F["Text Output"]
    end
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

**Diagram: Qwen-Audio Base Model High-Level Architecture**

Sources: [README.md:47-48](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:45-46](https://github.com/QwenLM/Qwen-Audio)

### Audio Processing Pipeline

The model processes audio inputs through a defined pipeline:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "Audio Tokenizer"
    participant Encoder as "Audio Encoder"
    participant LLM as "Language Model"
    
    User->>Tokenizer: Submit audio input
    Tokenizer->>Tokenizer: process_audio()
    Note over Tokenizer: Converts audio to required format
    Tokenizer->>Encoder: Preprocessed audio
    Encoder->>LLM: Audio embeddings
    LLM->>User: Generated text output
```

**Diagram: Audio Processing Sequence in Qwen-Audio Base Model**

Sources: [README.md:551-569](https://github.com/QwenLM/Qwen-Audio)

## Multi-Task Learning Framework

A key innovation in Qwen-Audio is its multi-task learning framework designed to handle over 30 different audio-related tasks. This framework enables:

1. Knowledge sharing between similar tasks
2. Reduction of interference between different tasks
3. Unified processing of diverse audio inputs

```mermaid
flowchart TD
    A["Audio Input"] --> B["Qwen-Audio Base Model"]
    B --> C["Task Type Identification"]
    
    C --> D["Speech Tasks"]
    C --> E["Sound Tasks"]
    C --> F["Music Tasks"]
    
    D --> D1["ASR"]
    D --> D2["Translation"]
    D --> D3["Timestamping"]
    D --> D4["Emotion Recognition"]
    
    E --> E1["Scene Classification"]
    E --> E2["Sound Captioning"]
    E --> E3["Sound Q&A"]
    
    F --> F1["Music Analysis"]
    F --> F2["Instrument Recognition"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

**Diagram: Multi-Task Learning Framework in Qwen-Audio**

Sources: [README.md:33-35](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:32-33](https://github.com/QwenLM/Qwen-Audio)

## Key Capabilities

The Qwen-Audio Base Model demonstrates strong performance across multiple audio understanding tasks:

| Capability | Description |
|------------|-------------|
| Speech Recognition | Transcription of speech to text (ASR) with high accuracy in multiple languages |
| Speech Translation | Converting speech in one language to text in another language |
| Audio Captioning | Generating descriptive captions for audio clips |
| Scene Classification | Identifying environments and contexts from audio |
| Timestamp Recognition | Recognizing specific word timing within audio |
| Emotion Recognition | Detecting emotional content in speech |
| Music Analysis | Understanding musical components, instruments, and characteristics |
| Sound Understanding | Comprehending and describing environmental sounds |

Sources: [README.md:58-59](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:55-56](https://github.com/QwenLM/Qwen-Audio)

## Performance Benchmarks

The Qwen-Audio Base Model achieves state-of-the-art results on several benchmarks without task-specific fine-tuning:

### Speech Recognition

| Dataset | Metric | Qwen-Audio Result | Notes |
|---------|--------|-------------------|-------|
| Librispeech test-clean | WER | 2.0 | Best compared to SpeechT5, SpeechNet, SLM-FT, SALMONN |
| Librispeech test-other | WER | 4.2 | Best compared to other models |
| Aishell1 test | WER | 1.3 | SOTA |

### Audio Understanding

| Dataset | Task | Metric | Qwen-Audio Result | Notes |
|---------|------|--------|-------------------|-------|
| Cochlscene | Scene Classification | ACC | 0.795 | SOTA |
| TUT2017 | Scene Classification | ACC | 0.649 | Outperforms Pengi (0.353) |
| VocalSound | Vocal Classification | ACC | 0.9289 | SOTA |
| ClothoAQA | Audio Q&A | ACC | 0.579 | SOTA |
| Clotho | Audio Captioning | SPIDEr | 0.288 | Outperforms previous models |

Sources: [README.md:72-462](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:69-465](https://github.com/QwenLM/Qwen-Audio)

## Technical Specifications

The Qwen-Audio Base Model has the following technical characteristics:

| Specification | Details |
|---------------|---------|
| Foundation Models | Qwen-7B (LLM), Whisper-large-v2 (Audio Encoder) |
| Input Types | Audio (speech, natural sounds, music), Text |
| Output Type | Text |
| Supported Languages | Multiple (including English, Chinese, German, Spanish, French, Italian) |
| Recommended GPU | CUDA 11.4+ |
| Memory Requirements | Approximately 24GB VRAM for default settings |
| Precision Options | FP16, BF16 support |
| Optimal Audio Length | Up to 30 seconds |

Sources: [README.md:476-480](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:475-480](https://github.com/QwenLM/Qwen-Audio)

## Basic Usage

The Qwen-Audio Base Model can be used with either the Hugging Face Transformers library or ModelScope. Here's a simplified example using Transformers:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", device_map="cuda", trust_remote_code=True).eval()

audio_url = "path/to/audio.flac"
sp_prompt = "<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>"
query = f"<audio>{audio_url}</audio>{sp_prompt}"
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
inputs = inputs.to(model.device)
pred = model.generate(**inputs, audio_info=audio_info)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False, audio_info=audio_info)
```

For more detailed usage instructions including different tasks and configurations, see [Usage Guide](#5) and [Inference with Transformers](#5.1).

Sources: [README.md:539-569](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:539-570](https://github.com/QwenLM/Qwen-Audio)

## Relation to Qwen-Audio-Chat

The relationship between the Qwen-Audio Base Model and Qwen-Audio-Chat is as follows:

```mermaid
flowchart LR
    A["Qwen-7B"] --> B["Qwen-Audio Base Model"]
    C["Whisper-large-v2"] --> B
    B --> D["Qwen-Audio-Chat"]
    
    E["Multi-task pre-training"] -.-> B
    F["Instruction fine-tuning"] -.-> D
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:1px,stroke-dasharray: 5 5
    style F stroke-width:1px,stroke-dasharray: 5 5
```

**Diagram: Relationship Between Models in the Qwen-Audio Family**

The Qwen-Audio Base Model serves as the foundation for Qwen-Audio-Chat, which is created by instruction fine-tuning the base model to enable conversational capabilities, multi-turn dialogues, and more interactive features.

Sources: [README.md:46-48](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:44-46](https://github.com/QwenLM/Qwen-Audio)

## Deployment Requirements

To effectively use the Qwen-Audio Base Model, the following system requirements are recommended:

- Python 3.8 or above
- PyTorch 1.12 or above (2.0+ recommended)
- CUDA 11.4 or above (for GPU users)
- FFmpeg
- Approximately 24GB VRAM for default GPU settings 
- Approximately 32GB RAM for CPU-only inference

Sources: [README.md:471-475](https://github.com/QwenLM/Qwen-Audio), [README_CN.md:476-480](https://github.com/QwenLM/Qwen-Audio)

---

# Page: Qwen-Audio-Chat Model

# Qwen-Audio-Chat Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



Qwen-Audio-Chat is an instruction-tuned multimodal large language model developed by Alibaba Cloud that enables conversational interactions with various types of audio inputs. Built on top of the Qwen-Audio base model (for details on the base model, see [Qwen-Audio Base Model](#3.1)), this model provides multi-turn dialogue capabilities with audio understanding for speech, music, environmental sounds, and more.

## Model Architecture

Qwen-Audio-Chat extends the Qwen-Audio base model through instruction fine-tuning to create a conversational AI assistant. The model maintains the same architecture as Qwen-Audio but has been aligned to follow human instructions and engage in multi-turn dialogues.

```mermaid
flowchart TD
    subgraph "Foundation Models"
        qwen7b["Qwen-7B\nLLM Component"]
        whisper["Whisper-large-v2\nAudio Encoder"]
    end
    
    subgraph "Qwen-Audio"
        qwenaudio["Multi-task Learning Framework"]
    end
    
    subgraph "Qwen-Audio-Chat"
        qwenaudiochat["Instruction-tuned\nConversational Model"]
    end
    
    qwen7b --> qwenaudio
    whisper --> qwenaudio
    qwenaudio --> qwenaudiochat
```

Sources: [README.md:45-48](), [README_CN.md:44-47]()

### Conversation Flow

The conversational flow in Qwen-Audio-Chat is handled through a specific processing pipeline that maintains context across multiple turns:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "AutoTokenizer"
    participant Model as "AutoModelForCausalLM"
    
    User->>Tokenizer: Audio + Text Query
    Tokenizer->>Tokenizer: process_audio()
    Tokenizer->>Model: Tokenized input
    Model->>Model: Generate response
    Model->>User: Text response
    
    Note over User,Model: First dialogue turn completed
    
    User->>Tokenizer: Follow-up query
    Tokenizer->>Model: New query + history
    Model->>Model: Generate with context
    Model->>User: Contextual response
```

Sources: [TUTORIAL.md:4-18](), [TUTORIAL_zh.md:4-18](), [README.md:515-527]()

## Key Features

Qwen-Audio-Chat offers several advanced capabilities that set it apart as a multimodal conversational model:

### 1. Multi-turn Dialogues

The model maintains conversation history, allowing for contextual follow-up questions about previously discussed audio content.

Sources: [README.md:33-36](), [README_CN.md:33-36]()

### 2. Multilingual Support

Qwen-Audio-Chat can process and respond to audio in multiple languages:
- Chinese (including dialects like Southwestern Mandarin)
- English
- Japanese
- Korean
- German
- Spanish
- Italian

Sources: [TUTORIAL.md:64-96](), [TUTORIAL_zh.md:64-96]()

### 3. Diverse Audio Understanding

The model can process various types of audio inputs:

| Audio Type | Examples | Capabilities |
|------------|----------|--------------|
| Human Speech | Conversations, monologues | Recognition, translation, emotion detection |
| Environmental Sounds | Glass breaking, nature sounds | Event detection, scene classification |
| Music | Instruments, songs | Style analysis, instrument identification |
| Vocal Sounds | Laughing, crying | Classification, emotion detection |

Sources: [README.md:31-36](), [TUTORIAL.md:115-154](), [TUTORIAL_zh.md:115-154]()

### 4. Multi-Audio Processing

Unique capability to analyze multiple audio inputs in a single query, allowing for comparative analysis or creative content generation based on multiple audio sources.

Sources: [TUTORIAL.md:186-238](), [TUTORIAL_zh.md:186-238]()

### 5. Speech Grounding

Can locate specific words or phrases within audio and provide timestamps, supporting both direct word searches and semantic queries (e.g., finding person names).

Sources: [TUTORIAL.md:237-284](), [TUTORIAL_zh.md:239-286]()

## Usage Guide

### Initialization

To use Qwen-Audio-Chat, you need to initialize the tokenizer and model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

# Default GPU inference (requires ~24GB VRAM)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                             device_map="cuda", 
                                             trust_remote_code=True).eval()
```

Sources: [README.md:499-510](), [README_CN.md:504-514]()

### Basic Conversation Flow

A typical conversation with Qwen-Audio-Chat follows this pattern:

```python
# First dialogue turn with audio
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'},  # Local path or URL
    {'text': 'What does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Second dialogue turn - follow-up question
response, history = model.chat(tokenizer, 'What language is being spoken?', history=history)
print(response)
```

The `history` parameter maintains the conversation context between turns.

Sources: [README.md:515-527](), [TUTORIAL.md:28-41](), [TUTORIAL_zh.md:28-41]()

### Multi-Audio Input

To process multiple audio inputs in a single query:

```python
query = tokenizer.from_list_format([
    {'audio': 'first_audio.wav'},
    {'audio': 'second_audio.wav'},
    {'text': 'Compare these two audio clips.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:186-207](), [TUTORIAL_zh.md:186-207]()

### Speech Grounding

To locate specific words or phrases within audio:

```python
query = tokenizer.from_list_format([
    {'audio': 'speech_audio.wav'},
    {'text': 'Find the word "example" in this speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
# Output will include timestamps in format: <|timestamp|>
```

Sources: [TUTORIAL.md:237-257](), [TUTORIAL_zh.md:239-258]()

## Technical Implementation

The Qwen-Audio-Chat model leverages a specialized processing pipeline for handling audio inputs:

```mermaid
flowchart LR
    subgraph "Input Processing"
        audio["Audio File/URL"] --> pre["Tokenizer.process_audio()"]
        text["Text Query"] --> tok["Tokenization"]
        pre --> tok
    end
    
    subgraph "Model Pipeline"
        tok --> enc["Audio Encoder\n(Whisper-large-v2)"]
        enc --> llm["Language Model\n(Qwen-7B)"]
        llm --> gen["Response Generation"]
    end
    
    subgraph "History Management"
        hist["Conversation History"] --> llm
        gen --> hist
    end
    
    gen --> out["Text Output"]
```

The workflow involves:
1. Audio processing via the tokenizer's specialized method
2. Encoding of audio features using the Whisper-large-v2 derived encoder
3. Processing by the language model component (based on Qwen-7B)
4. Maintaining conversation context through the history parameter

Sources: [README.md:499-527](), [TUTORIAL.md:4-18]()

## Deployment Options

Qwen-Audio-Chat supports several deployment options for different hardware configurations:

| Configuration | Code | Hardware Requirements |
|---------------|------|------------------------|
| BF16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, bf16=True)` | A100, H100, RTX3060, RTX3070 |
| FP16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, fp16=True)` | V100, P100, T4 |
| CPU Only | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cpu", trust_remote_code=True)` | ~32GB RAM |
| Default GPU | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True)` | ~24GB VRAM |

Sources: [README.md:507-510](), [README_CN.md:507-514]()

## Performance Considerations

For optimal performance with Qwen-Audio-Chat:

1. **Audio Length**: The model performs best with audio clips under 30 seconds
2. **Memory Requirements**: 
   - GPU inference typically requires around 24GB VRAM
   - CPU inference requires approximately 32GB RAM
3. **Python Environment**: Requires Python 3.8+ and PyTorch 1.12+ (2.0+ recommended)
4. **FFmpeg Dependency**: Required for audio processing

Sources: [README.md:472-476](), [README_CN.md:475-481](), [README.md:490]()

## Demonstration Options

A web UI demo is available for interactive exploration of Qwen-Audio-Chat's capabilities:

```
pip install -r requirements_web_demo.txt
python web_demo_audio.py
```

Sources: [README.md:629-641](), [README_CN.md:639-653]()

## Conclusion

Qwen-Audio-Chat represents a significant advancement in audio-language models, offering a versatile, conversational interface for interacting with a wide range of audio content. Its ability to understand context, process multiple audio inputs, and provide detailed analysis makes it suitable for various applications in audio understanding, transcription, and multimodal dialogue systems.

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [FAQ_zh.md](FAQ_zh.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This guide provides comprehensive instructions for installing and setting up Qwen-Audio and Qwen-Audio-Chat models on your system. It covers system requirements, installation methods, and configuration options to prepare your environment for using these audio language models. For information about how to use the models after installation, please see the [Usage Guide](#5).

## System Requirements

Before installing Qwen-Audio, ensure your system meets the following requirements:

| Requirement | Minimum | Recommended |
|-------------|---------|-------------|
| Python      | 3.8+    | 3.8 or newer |
| PyTorch     | 1.12+   | 2.0 or newer |
| CUDA (for GPU users) | Compatible with PyTorch | 11.4 or newer |
| RAM (CPU inference) | 32GB | 64GB |
| GPU VRAM | 24GB | 32GB or more |
| Additional Software | FFmpeg | FFmpeg |

Sources: [README.md:471-475](), [README_CN.md:476-480]()

## Installation Process Overview

The installation process for Qwen-Audio follows these main steps:

```mermaid
flowchart TD
    A["Prerequisites Check"] --> B["Install Dependencies"]
    B --> C["Choose Installation Method"]
    C -->|Hugging Face| D["Load via Transformers"]
    C -->|ModelScope| E["Load via ModelScope"]
    D --> F["Configure Model Settings"]
    E --> F
    F --> G["Verify Installation"]
```

Sources: [README.md:478-488](), [README_CN.md:482-493]()

## Basic Installation

### 1. Install Dependencies

First, clone the repository or download the required files, then install dependencies:

```bash
# Clone the repository (optional)
git clone https://github.com/QwenLM/Qwen-Audio.git
cd Qwen-Audio

# Install dependencies
pip install -r requirements.txt
```

This installs the necessary Python packages, including transformers, torch, and audio processing libraries.

Sources: [README.md:489](), [README_CN.md:489]()

### 2. FFmpeg Installation

FFmpeg is required for audio processing. Install it based on your operating system:

- **Linux (Ubuntu/Debian)**:
  ```bash
  sudo apt update
  sudo apt install ffmpeg
  ```

- **macOS** (using Homebrew):
  ```bash
  brew install ffmpeg
  ```

- **Windows**:
  Download from the [FFmpeg website](https://ffmpeg.org/download.html) and add to your PATH.

## Loading Models

Qwen-Audio models can be loaded using either Hugging Face Transformers or ModelScope. The model architecture integrates multiple components as shown below:

```mermaid
graph TD
    subgraph "Qwen-Audio System Components"
        A["Audio Encoder<br>(Whisper-large-v2)"] --> C["Qwen-Audio Model"]
        B["Language Model<br>(Qwen-7B)"] --> C
        C --> D["Qwen-Audio-Chat Model<br>(instruction tuned)"]
    end
    
    subgraph "Loading Options"
        E["Hugging Face<br>Transformers"] --> C
        E --> D
        F["ModelScope<br>Library"] --> C
        F --> D
    end
```

Sources: [README.md:45-48](), [README_CN.md:44-47]()

### 3. Loading with Hugging Face Transformers

Use the following code to load Qwen-Audio models directly from Hugging Face:

#### For Qwen-Audio-Chat

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

# Load model (choose one option based on your hardware)
# Default GPU (CUDA) - requires ~24GB VRAM
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()

# Alternatively:
# BF16 precision - for A100, H100, RTX3060, RTX3070, etc.
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="auto", 
#                                             trust_remote_code=True, 
#                                             bf16=True).eval()

# FP16 precision - for V100, P100, T4, etc.
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="auto", 
#                                             trust_remote_code=True, 
#                                             fp16=True).eval()

# CPU-only - requires ~32GB RAM
# model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
#                                             device_map="cpu", 
#                                             trust_remote_code=True).eval()
```

#### For Qwen-Audio (base model)

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

# Load tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)

# Load model (choose based on hardware)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", 
                                           device_map="cuda", 
                                           trust_remote_code=True).eval()
```

Sources: [README.md:492-561](), [README_CN.md:494-571]()

### 4. Loading with ModelScope

If you encounter issues downloading from Hugging Face, you can use ModelScope:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model to local directory
model_id = 'qwen/Qwen-Audio-Chat'  # or 'qwen/Qwen-Audio' for base model
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)

# Load from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="auto",  # Adjust based on hardware
    trust_remote_code=True
).eval()
```

Sources: [README.md:574-623](), [README_CN.md:577-635]()

## Precision Configuration Options

```mermaid
flowchart LR
    A["Hardware Type"] --> B{"GPU Type?"}
    B -->|"A100/H100<br>RTX 3060/3070"| C["BF16 Precision<br>bf16=True"]
    B -->|"V100/P100/T4"| D["FP16 Precision<br>fp16=True"]
    B -->|"Limited VRAM"| E["CPU Mode<br>device_map='cpu'"]
    B -->|"Standard GPU"| F["Default CUDA<br>device_map='cuda'"]
```

When loading models, select the appropriate precision option based on your hardware:

| Hardware Type | Recommended Setting | Notes |
|---------------|---------------------|-------|
| A100, H100, RTX3060/3070 | `bf16=True` | Saves VRAM while maintaining good performance |
| V100, P100, T4 | `fp16=True` | Best option for these GPU types |
| Limited GPU memory | `device_map="cpu"` | Requires ~32GB system RAM |
| Standard setup | `device_map="cuda"` | Default, requires ~24GB VRAM |

Sources: [README.md:503-510](), [README_CN.md:507-514]()

## Setting Up the Web UI Demo

To use the interactive web UI demo:

1. Install additional dependencies:
   ```bash
   pip install -r requirements_web_demo.txt
   ```

2. Run the web demo:
   ```bash
   python web_demo_audio.py
   ```

3. Open the generated link in your browser to access the interface.

Sources: [README.md:629-641](), [README_CN.md:639-653]()

## Troubleshooting Common Issues

### Missing Dependencies

If you encounter errors about missing packages:

```
transformers_stream_generator/tiktoken/accelerate not found
```

Solution: Ensure you've installed all dependencies with:
```bash
pip install -r requirements.txt
```

Sources: [FAQ.md:17-19](), [FAQ_zh.md:17-19]()

### Tokenizer Issues

If you encounter errors about missing `qwen.tiktoken`:

This is the merge file for the tokenizer. Make sure you've used [git-lfs](https://git-lfs.com) when cloning the repository, or download the file directly from the repository.

Sources: [FAQ.md:13-15](), [FAQ_zh.md:13-15]()

### Transformers Version

If you encounter compatibility issues with the transformers library, version 4.32.0 is recommended.

Sources: [FAQ.md:5-7](), [FAQ_zh.md:5-7]()

### Model Loading Problems

If you can't load the model locally:
- Check that your code is updated to the latest version
- Verify that all checkpoint files were correctly downloaded
- For local loading issues, try the ModelScope approach outlined above

Sources: [FAQ.md:9-11](), [FAQ_zh.md:9-11]()

## Memory Requirements

```mermaid
graph TD
    subgraph "Memory Requirements"
        A["CPU Inference"] --> B["~32GB System RAM"]
        C["GPU Inference"] --> D["~24GB VRAM"]
        E["Loading Options"] --> F["Full Precision<br>(High Memory)"]
        E --> G["Mixed Precision<br>(BF16/FP16)"]
        G --> H["Reduced Memory Usage"]
    end
```

- CPU inference requires approximately 32GB of system RAM
- GPU inference requires approximately 24GB of VRAM in default settings
- Using mixed precision (BF16/FP16) can reduce memory requirements

Sources: [README.md:507-510](), [README_CN.md:511-514]()

## Next Steps

After successfully installing Qwen-Audio, you're ready to use the models for various audio tasks. For detailed instructions on how to use these models, please refer to the [Usage Guide](#5) and [Tutorials](#6).

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)

</details>



This guide provides comprehensive instructions for using the Qwen-Audio models for various audio understanding tasks. It covers both basic and advanced usage patterns, including how to initialize models, process audio inputs, conduct multi-turn conversations, and perform specialized audio tasks.

For installation instructions, see [Installation Guide](#4). For detailed tutorials on specific tasks, see the [Tutorials](#6) section.

## Model Options

Qwen-Audio provides two main models that serve different purposes:

1. **Qwen-Audio**: The base pre-trained model for audio understanding tasks
2. **Qwen-Audio-Chat**: A model fine-tuned for conversational interactions

```mermaid
flowchart TD
    A["Qwen-Audio"] --> B["Qwen-Audio-Chat"]
    
    subgraph "Model Capabilities"
        C["ASR"]
        D["Translation"]
        E["Captioning"]
        F["Classification"]
        G["Q&A"]
        H["Timestamp Recognition"]
    end
    
    A --> C & D & E & F & G & H
    B --> C & D & E & F & G & H
    
    style A stroke-width:2px
    style B stroke-width:3px
    style C stroke-width:1px
    style D stroke-width:1px
    style E stroke-width:1px
    style F stroke-width:1px
    style G stroke-width:1px
    style H stroke-width:1px
```

Sources: [README.md:45-49]()

## Basic Usage

### Using with Transformers

Qwen-Audio and Qwen-Audio-Chat can be used with the Hugging Face Transformers library. Below are the basic steps for initializing and using the models.

#### Initializing Qwen-Audio-Chat

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig
import torch

# Optional: Set seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

# Initialize model (default GPU)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()
```

Sources: [README.md:494-514]()

#### Using Qwen-Audio-Chat for Conversations

```python
# First turn
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'},  # Local path or URL
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)

# Second turn (using conversation history)
response, history = model.chat(tokenizer, 'Follow-up question', history=history)
```

Sources: [README.md:519-531]()

#### Using Qwen-Audio Base Model

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", 
                                            device_map="cuda", 
                                            trust_remote_code=True).eval()

# Process audio input
audio_url = "path/to/audio.flac"
sp_prompt = "<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>"
query = f"<audio>{audio_url}</audio>{sp_prompt}"
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
inputs = inputs.to(model.device)
pred = model.generate(**inputs, audio_info=audio_info)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False, audio_info=audio_info)
```

Sources: [README.md:538-569]()

### Using with ModelScope

If you prefer using ModelScope, you can follow these steps:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

model_id = 'qwen/Qwen-Audio-Chat'
revision = 'master'

# Download model
model_dir = snapshot_download(model_id, revision=revision)

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir
model = AutoModelForCausalLM.from_pretrained(model_dir, 
                                            device_map="auto", 
                                            trust_remote_code=True).eval()

# Use the model as with Transformers
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'},
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [README.md:590-623]()

## Input Processing Flow

The following diagram shows how audio and text inputs are processed through the Qwen-Audio system:

```mermaid
flowchart LR
    A["Audio Input"] --> B["tokenizer.process_audio()"]
    C["Text Input"] --> D["tokenizer.from_list_format()"]
    B --> E["Tokenized Inputs"]
    D --> E
    E --> F["model.chat() / model.generate()"]
    F --> G["Response Text"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [README.md:519-531](), [README.md:553-558]()

## Conversational Flow

For multi-turn conversations with Qwen-Audio-Chat, the system maintains context through a conversation history:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "tokenizer.from_list_format()"
    participant Model as "model.chat()"
    
    User->>Tokenizer: Audio + Text Query
    Tokenizer->>Model: Tokenized Input (history=None)
    Model->>User: Response, history
    
    User->>Model: Follow-up Query (with history)
    Model->>User: Response with context, updated history
    
    User->>Model: Another Query (with updated history)
    Model->>User: Response with full context, final history
    
    style Tokenizer stroke-width:2px
    style Model stroke-width:2px
```

Sources: [README.md:519-531](), [TUTORIAL.md:46-60]()

## Advanced Usage Options

### Hardware Configuration Options

Qwen-Audio supports different precision formats to optimize for various hardware:

| Configuration | Code Example | Recommended For | Notes |
|---------------|--------------|-----------------|-------|
| BF16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, bf16=True)` | A100, H100, RTX3060, RTX3070 | Saves memory |
| FP16 Precision | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, fp16=True)` | V100, P100, T4 | Saves memory |
| CPU Only | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cpu", trust_remote_code=True)` | Systems without GPU | Requires ~32GB RAM |
| CUDA (Default) | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True)` | Systems with GPU | Requires ~24GB VRAM |

Sources: [README.md:507-514]()

## Task-Specific Usage Patterns

### Speech Recognition and Translation

To perform basic speech recognition:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/speech.mp3'},
    {'text': 'Recognize the speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:71-76]()

### Sound Understanding and Environmental Audio

For recognizing and reasoning about environmental sounds:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/sound.mp3'},
    {'text': 'What is this sound? What might have caused it?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:121-126]()

### Music Analysis

For analyzing musical content:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/music.wav'},
    {'text': 'What instruments do you hear? Describe the mood of this music.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:161-166]()

### Multi-Audio Processing

Qwen-Audio-Chat can process multiple audio inputs in a single query:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/first_audio.wav'},
    {'audio': 'path/to/second_audio.wav'},
    {'text': 'Compare these two audio samples. How are they different?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:194-200]()

### Speech Grounding (Timestamp Extraction)

Qwen-Audio-Chat can locate specific words or phrases within an audio file and provide timestamps:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/speech.wav'},
    {'text': 'Find the word "example" in this audio'},
])
response, history = model.chat(tokenizer, query=query, history=None)
# Response will include timestamps like: "The word 'example' starts at <|2.33|> seconds and ends at <|3.26|> seconds."
```

Sources: [TUTORIAL.md:245-251]()

## Web UI Demo

For a more interactive experience, you can use the provided web UI demo:

```bash
pip install -r requirements_web_demo.txt
python web_demo_audio.py
```

Then open the provided URL in your browser to interact with the model through a graphical interface.

Sources: [README.md:642-653]()

## Performance Considerations

- Qwen-Audio models perform best with audio clips under 30 seconds in length
- For longer audio, consider splitting it into smaller segments
- BF16 or FP16 precision can significantly reduce memory requirements on compatible hardware
- Multi-turn conversations maintain context but require more memory as the history grows

Sources: [README.md:492]()

## API Overview

Here's a summary of the key functions and methods for using Qwen-Audio:

```mermaid
classDiagram
    class AutoTokenizer {
        +from_pretrained(model_name, trust_remote_code)
        +from_list_format(list_data)
        +process_audio(query)
    }
    
    class AutoModelForCausalLM {
        +from_pretrained(model_name, device_map, trust_remote_code)
        +chat(tokenizer, query, history)
        +generate(inputs, audio_info)
    }
    
    AutoTokenizer -- AutoModelForCausalLM : works with >
    
    style AutoTokenizer stroke-width:2px
    style AutoModelForCausalLM stroke-width:2px
```

Sources: [README.md:494-514](), [README.md:552-558]()

## Supported Languages and Audio Types

Qwen-Audio-Chat supports multiple languages and audio types:

| Category | Supported Types |
|----------|----------------|
| Languages | English, Chinese (including dialects), Japanese, Korean, German, Spanish, Italian |
| Audio Types | Human Speech, Environmental Sounds, Music, Songs |
| Tasks | Speech Recognition, Translation, Captioning, Classification, Question & Answer, Timestamp Recognition |

Sources: [README.md:31-36](), [TUTORIAL.md:65-69]()

With this guide, you should be able to effectively use Qwen-Audio models for a wide range of audio understanding tasks. For more specific examples and detailed tutorials, refer to the [Tutorials](#6) section.

---

# Page: Inference with Transformers

# Inference with Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [TUTORIAL.md](TUTORIAL.md)

</details>



This page provides a detailed guide on how to perform inference with Qwen-Audio models using the Hugging Face Transformers library. For information about inference using ModelScope, see [Inference with ModelScope](#5.2).

## Overview of Inference Pipeline

The inference process with Transformers follows a structured pipeline that processes audio inputs and generates text outputs. The following diagram illustrates this pipeline:

```mermaid
flowchart LR
    A["Audio File/URL"] --> B["tokenizer.process_audio()"]
    C["Text Input"] --> D["Tokenization"]
    B --> D
    D --> E["Tokenized Input"]
    E --> F["model.generate() / model.chat()"]
    F --> G["Generated Tokens"]
    G --> H["tokenizer.decode()"]
    H --> I["Text Output"]
```

Sources: [README.md:494-528](), [README_CN.md:496-533]()

## Setting Up the Environment

Before running inference, ensure you have the necessary dependencies installed:

```
pip install -r requirements.txt
```

The primary requirements include:
- Python 3.8+
- PyTorch 1.12+ (2.0+ recommended)
- Transformers 4.32.0+ 
- FFmpeg (for audio processing)

Sources: [README.md:471-475](), [README_CN.md:476-480]()

## Model Initialization

There are two main models in the Qwen-Audio family that you can use for inference:

1. **Qwen-Audio**: The base model initialized from Qwen-7B and Whisper-large-v2
2. **Qwen-Audio-Chat**: The instruction-tuned conversational model built on top of Qwen-Audio

```mermaid
graph TD
    A["AutoTokenizer.from_pretrained()"] --> B["Tokenizer"]
    C["AutoModelForCausalLM.from_pretrained()"] --> D["Model"]
    
    subgraph "Initialization Options"
        E["Model Type: Qwen-Audio / Qwen-Audio-Chat"]
        F["Precision: FP32 / BF16 / FP16"]
        G["Device Mapping: auto / cuda / cpu"]
    end
    
    E --> A
    E --> C
    F --> C
    G --> C
```

Sources: [README.md:494-510](), [README_CN.md:496-514]()

## Inference with Qwen-Audio-Chat

### Basic Usage

Qwen-Audio-Chat provides a straightforward chat interface for interacting with audio inputs:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True).eval()

# First turn of conversation
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'}, # Local path or URL
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)

# Follow-up questions using conversation history
response, history = model.chat(tokenizer, 'What language is being spoken?', history=history)
```

The `from_list_format` method allows you to combine multiple audio files and text in a single query, supporting multi-modal inputs.

Sources: [README.md:515-527](), [README_CN.md:518-532](), [TUTORIAL.md:28-62]()

### Precision Options

You can specify different precision formats depending on your hardware capabilities:

| Precision | Recommended Hardware | Code Example |
|-----------|---------------------|--------------|
| BF16      | A100, H100, RTX3060, RTX3070 | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, bf16=True).eval()` |
| FP16      | V100, P100, T4 | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="auto", trust_remote_code=True, fp16=True).eval()` |
| FP32 (default) | Any GPU | `model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True).eval()` |

Sources: [README.md:503-510](), [README_CN.md:507-514]()

### Multi-audio Inference

Qwen-Audio-Chat can process multiple audio files in a single query:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio1.wav'},
    {'audio': 'path/to/audio2.wav'},
    {'text': 'Compare these two audio files'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Sources: [TUTORIAL.md:186-206]()

## Inference with Qwen-Audio Base Model

While Qwen-Audio-Chat offers a high-level chat interface, the Qwen-Audio base model requires a more explicit approach:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio", device_map="cuda", trust_remote_code=True).eval()

audio_url = "path/to/audio.flac"
sp_prompt = "<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>"
query = f"<audio>{audio_url}</audio>{sp_prompt}"
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
inputs = inputs.to(model.device)
pred = model.generate(**inputs, audio_info=audio_info)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False, audio_info=audio_info)
```

The key differences in using the base model are:
1. Explicit formatting of the query with special tokens
2. Manual processing of audio using `tokenizer.process_audio()`
3. Direct call to `model.generate()` instead of `model.chat()`

Sources: [README.md:532-560](), [README_CN.md:539-568]()

## Audio Processing Pipeline

The following diagram illustrates the detailed audio processing pipeline during inference:

```mermaid
flowchart TD
    A["Audio Input"] --> B["tokenizer.process_audio()"]
    B --> C["Audio Feature Extraction"]
    C --> D["Audio Embeddings"]
    
    E["Text Input"] --> F["Tokenization"]
    F --> G["Text Tokens"]
    
    D --> H["Combined Input"]
    G --> H
    
    H --> I["model.generate() / model.chat()"]
    I --> J["Output Tokens"]
    J --> K["tokenizer.decode()"]
    K --> L["Final Text Output"]
    
    subgraph "Audio Encoder (Whisper-large-v2)"
        C
    end
    
    subgraph "Language Model (Qwen-7B)"
        I
    end
```

Sources: [README.md:30-36](), [README_CN.md:30-35]()

## Device Mapping Options

Qwen-Audio models support different device configurations for inference:

| Device Option | Description | Memory Requirement | Code Example |
|---------------|-------------|-------------------|--------------|
| "auto" | Automatically distributes model across available devices | Varies | `device_map="auto"` |
| "cuda" | Loads model on GPU | ~24GB VRAM | `device_map="cuda"` |
| "cpu" | Loads model on CPU only | ~32GB RAM | `device_map="cpu"` |

Sources: [README.md:507-510](), [README_CN.md:511-514]()

## Loading Local Model Checkpoints

If you have issues downloading from Hugging Face, you can download from ModelScope and load locally:

```python
from modelscope import snapshot_download
from transformers import AutoModelForCausalLM, AutoTokenizer

# Download model checkpoint to local directory
model_id = 'qwen/Qwen-Audio-Chat'
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)

# Load from local directory
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(
    model_dir,
    device_map="cuda",
    trust_remote_code=True
).eval()
```

Sources: [README.md:566-582](), [README_CN.md:574-592]()

## Common Use Cases

Qwen-Audio models support a wide range of audio understanding tasks:

| Task Type | Description | Example Use |
|-----------|-------------|-------------|
| Speech Recognition | Transcribe speech to text | Transcribing meeting recordings |
| Speech Translation | Translate speech to text in another language | Cross-language communication |
| Sound Understanding | Identify environmental sounds | Sound event detection |
| Music Analysis | Analyze musical content | Instrument identification |
| Speech Grounding | Locate specific words/phrases in audio | Finding keywords in recordings |
| Multi-audio Analysis | Compare or relate multiple audio inputs | Comparing speaker emotions |

For specific examples of these use cases, see the [Tutorial](#6) section.

Sources: [TUTORIAL.md:1-3](), [README.md:33-37]()

## Troubleshooting

Common issues when performing inference:

| Issue | Possible Solution |
|-------|------------------|
| Missing dependencies | Ensure you've installed all required packages with `pip install -r requirements.txt` |
| Out of memory errors | Try using a lower precision (e.g., bf16/fp16) or move to CPU inference with `device_map="cpu"` |
| Tokenizer errors | Make sure you've downloaded all files including tokenizer merge files |
| Unexpected generation | Check if you're loading the correct model (Chat vs. Base) |
| Poor performance on long sequences | Ensure NTK is applied with `use_dynamic_ntk` and `use_logn_attn` set to `true` |

For more troubleshooting advice, see the [Troubleshooting FAQ](#8) section.

Sources: [FAQ.md:1-55]()

## Performance Considerations

For optimal inference performance, consider the following:

1. **Audio Length**: Models perform best with audio clips under 30 seconds
2. **Batch Processing**: Processing multiple queries at once can improve throughput
3. **Precision vs. Speed**: Lower precision (BF16/FP16) offers faster inference at slight quality cost
4. **Device Selection**: GPUs provide significant speedup over CPU inference

Sources: [README.md:488](), [README_CN.md:492]()

---

# Page: Inference with ModelScope

# Inference with ModelScope

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides a detailed guide on using ModelScope to run inference with Qwen-Audio and Qwen-Audio-Chat models. ModelScope is an open-source platform for Model-as-a-Service (MaaS) that provides flexible and cost-effective model services to AI developers. If you're looking for inference using the Hugging Face Transformers library instead, please refer to [Inference with Transformers](#5.1).

## Introduction to ModelScope for Qwen-Audio

ModelScope offers an alternative way to access and run Qwen-Audio models, with particular advantages for users who may face connectivity issues with Hugging Face or prefer Alibaba Cloud's ecosystem. It provides convenient model downloading capabilities and maintains compatibility with the Transformers API pattern.

```mermaid
flowchart TD
    subgraph "ModelScope Framework"
        A["modelscope.snapshot_download()"] --> B["Local Model Directory"]
        B --> C["modelscope.AutoTokenizer"]
        B --> D["modelscope.AutoModelForCausalLM"]
    end
    
    subgraph "Inference Components"
        C --> E["Tokenizer Instance"]
        D --> F["Model Instance"]
        E --> G["tokenizer.from_list_format()"]
        G --> H["Processed Query"]
        H --> I["model.chat()"]
        F --> I
        I --> J["Generated Response"]
    end
```

Sources: [README.md:590-624](), [README_CN.md:596-633]()

## Installation and Setup

Before using ModelScope for inference with Qwen-Audio models, you'll need to install the required dependencies and set up your environment.

### Prerequisites

- Python 3.8 or above
- PyTorch 1.12 or above (2.0+ recommended)
- CUDA 11.4 or above (for GPU users)
- FFmpeg

### Installation Steps

1. Clone the repository and install dependencies:

```bash
git clone https://github.com/QwenLM/Qwen-Audio.git
cd Qwen-Audio
pip install -r requirements.txt
```

2. Make sure your environment has sufficient resources:
   - For GPU inference: ~24GB VRAM
   - For CPU inference: ~32GB RAM

Sources: [README.md:471-475](), [README.md:482-489]()

## Downloading Models with ModelScope

The first step in using ModelScope is to download the model checkpoints. ModelScope provides a simple function called `snapshot_download` that handles this process:

```mermaid
flowchart LR
    A["Start"] --> B["Import modelscope libraries"]
    B --> C["Define model_id and revision"]
    C --> D["Call snapshot_download()"]
    D --> E["Get local model directory path"]
    E --> F["Initialize tokenizer and model"]
    F --> G["Ready for inference"]
```

Here's how to download the model using ModelScope:

```python
from modelscope import snapshot_download

model_id = 'qwen/Qwen-Audio-Chat'  # or 'qwen/Qwen-Audio' for the base model
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)
```

The `snapshot_download` function downloads the model files to a local directory and returns the path, which you'll use to load the model.

Sources: [README.md:570-574](), [README_CN.md:597-603]()

## Inference with Qwen-Audio-Chat

Here's how to use ModelScope for inference with the Qwen-Audio-Chat model:

### Basic Usage

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

# Download model
model_id = 'qwen/Qwen-Audio-Chat'
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)

# Set random seed for reproducibility
torch.manual_seed(1234)

# Initialize tokenizer
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
if not hasattr(tokenizer, 'model_dir'):
    tokenizer.model_dir = model_dir

# Initialize model (default GPU inference)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True).eval()

# First dialogue turn with audio input
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio/file.flac'},  # Local path or URL
    {'text': 'what does the person say?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)

# Second dialogue turn
response, history = model.chat(tokenizer, 'Follow-up question', history=history)
print(response)
```

### Device Options

You can specify different device options depending on your hardware:

```python
# Use BF16 precision (recommended for A100, H100, RTX3060, RTX3070, etc.)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True, bf16=True).eval()

# Use FP16 precision (recommended for V100, P100, T4, etc.)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True, fp16=True).eval()

# Use CPU only (requires ~32GB memory)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="cpu", trust_remote_code=True).eval()
```

Sources: [README.md:589-624](), [README_CN.md:596-633]()

## Inference with Qwen-Audio Base Model

Using the base Qwen-Audio model is slightly different from using the Chat model. Here's how to do it with ModelScope:

```python
from modelscope import snapshot_download, AutoModelForCausalLM, AutoTokenizer
import torch

# Download the base model
model_id = 'qwen/Qwen-Audio'
revision = 'master'
model_dir = snapshot_download(model_id, revision=revision)

torch.manual_seed(1234)

# Initialize tokenizer and model
tokenizer = AutoTokenizer.from_pretrained(model_dir, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(model_dir, device_map="auto", trust_remote_code=True).eval()

# Prepare audio input with the appropriate prompt
audio_path = "path/to/your/audio.flac"
sp_prompt = "<|startoftranscription|><|en|><|transcribe|><|en|><|notimestamps|><|wo_itn|>"
query = f"<audio>{audio_path}</audio>{sp_prompt}"

# Process the audio
audio_info = tokenizer.process_audio(query)
inputs = tokenizer(query, return_tensors='pt', audio_info=audio_info)
inputs = inputs.to(model.device)

# Generate response
pred = model.generate(**inputs, audio_info=audio_info)
response = tokenizer.decode(pred.cpu()[0], skip_special_tokens=False, audio_info=audio_info)
print(response)
```

Note that the base model requires different prompting than the Chat model, using special tokens to indicate the desired task.

Sources: [README.md:530-561]()

## Comparison with Transformers

While the ModelScope and Transformers approaches are similar, there are a few key differences:

| Feature | ModelScope | Transformers |
|---------|------------|--------------|
| Model Source | Alibaba Cloud ModelScope | Hugging Face Hub |
| Download Method | `snapshot_download()` | Direct from Hub |
| Performance | Similar | Similar |
| Additional Features | Integration with Alibaba Cloud ecosystem | Integration with Hugging Face ecosystem |
| Import Pattern | `from modelscope import ...` | `from transformers import ...` |

The actual model interaction API (like `model.chat()`) is identical between the two approaches once the model is loaded.

```mermaid
flowchart TD
    subgraph "Model Loading Approaches"
        A["User"] --> B["Choose Library"]
        B --> C["ModelScope"]
        B --> D["Transformers"]
        
        C --> E["snapshot_download()"]
        E --> F["Local Model Files"]
        
        D --> G["Direct Hub Access"]
        G --> H["Remote Model Files"]
        
        F --> I["tokenizer + model init"]
        H --> I
        
        I --> J["Common Inference API"]
        J --> K["model.chat()"]
        K --> L["tokenizer.decode()"]
    end
```

Sources: [README.md:479-583](), [README_CN.md:486-595]()

## Handling Multi-turn Conversations

Both Qwen-Audio and Qwen-Audio-Chat models can handle multi-turn conversations, with the Chat model being specifically designed for this purpose. Here's how to handle a multi-turn conversation with Qwen-Audio-Chat using ModelScope:

```python
# Initial query with audio
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.flac'}, 
    {'text': 'What is this sound?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print("AI:", response)

# Follow-up question
query2 = "When does the specific sound start in the audio?"
response2, history = model.chat(tokenizer, query2, history=history)
print("AI:", response2)

# Another follow-up
query3 = "Can you describe the audio in more detail?"
response3, history = model.chat(tokenizer, query3, history=history)
print("AI:", response3)
```

The `history` parameter is crucial as it maintains the conversation context between turns, allowing the model to provide coherent responses to follow-up questions.

Sources: [README.md:612-624](), [README_CN.md:622-634]()

## Processing Multiple Audio Files

You can process multiple audio files in a single query by including them in the list format:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/first_audio.flac'},
    {'text': 'This is the first audio.'},
    {'audio': 'path/to/second_audio.flac'},
    {'text': 'This is the second audio. Compare these two audio files.'}
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

This capability is especially useful for tasks that require comparing or analyzing multiple audio sources together.

Sources: [README.md:516-519](), [README_CN.md:520-523]()

## Performance Considerations

When using ModelScope for inference with Qwen-Audio models, consider these performance tips:

1. **Precision Options**: 
   - Use BF16 precision on A100, H100, RTX3060, RTX3070 GPUs
   - Use FP16 precision on V100, P100, T4 GPUs

2. **Memory Requirements**:
   - GPU inference: ~24GB VRAM
   - CPU inference: ~32GB RAM

3. **Audio Length**: Qwen-Audio models currently perform best with audio clips under 30 seconds.

Sources: [README.md:603-610](), [README_CN.md:613-620](), [README.md:489]()

## Troubleshooting

If you encounter issues when using ModelScope for inference, check these common solutions:

1. Ensure you have the latest version of required packages:
   ```bash
   pip install -U modelscope transformers
   ```

2. If model downloading fails, check your network connection to Alibaba Cloud servers.

3. For more detailed troubleshooting, refer to the [Troubleshooting FAQ](#8) section.

Sources: [FAQ.md:3-20]()

## Conclusion

ModelScope provides a reliable alternative to Hugging Face Transformers for running inference with Qwen-Audio models, particularly for users who might face connectivity issues with Hugging Face or who are already using other Alibaba Cloud services. The API patterns are very similar between the two approaches, making it easy to switch between them as needed.

For more advanced usage scenarios, including multi-audio processing, speech grounding with timestamps, and specific audio understanding tasks, please refer to the [Tutorial](#6) section.

---

# Page: Web UI Demo

# Web UI Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [README.md](README.md)
- [README_CN.md](README_CN.md)

</details>



This page provides documentation for the web-based user interface demo included in the Qwen-Audio repository. The Web UI allows developers and end users to interact with the Qwen-Audio-Chat model through a graphical interface without writing code. For command-line usage of the model API, see [Inference with Transformers](#5.1) or [Inference with ModelScope](#5.2).

## 1. Overview

The Qwen-Audio Web UI is a browser-based demonstration application that provides an intuitive interface for interacting with the Qwen-Audio-Chat model. It allows users to:

- Upload audio files or provide URLs to audio content
- Transcribe spoken content in multiple languages
- Analyze and understand various types of audio (speech, music, environmental sounds)
- Have multi-turn conversations that incorporate both audio and text inputs
- Generate text responses based on audio content

The demo serves as both a showcase of the model's capabilities and a practical tool for testing various audio understanding tasks.

Sources: [README.md:629-641](), [README_CN.md:641-653]()

## 2. Installation Requirements

Before running the Web UI demo, ensure you have the necessary dependencies installed:

1. First, install the basic requirements for the Qwen-Audio models:
```bash
pip install -r requirements.txt
```

2. Then, install the additional dependencies specific to the web demo:
```bash
pip install -r requirements_web_demo.txt
```

The `requirements_web_demo.txt` file includes packages needed to run the web interface (such as Gradio) that aren't required for using the model directly via API.

Sources: [README.md:632-635](), [README_CN.md:644-647]()

## 3. Running the Demo

To start the Web UI demo:

1. Make sure you've completed the installation steps above
2. Run the following command:
```bash
python web_demo_audio.py
```
3. After initialization, a local URL (typically http://127.0.0.1:7860) will be generated
4. Click on the URL or copy it to your web browser to access the demo interface

The demo will load the Qwen-Audio-Chat model, which requires approximately 24GB of GPU memory when using default precision settings. If you have limited GPU memory, the demo script may offer options for loading the model with reduced precision (FP16/BF16) or on CPU.

Sources: [README.md:637-641](), [README_CN.md:649-653]()

## 4. Demo Architecture

The Web UI demo follows a client-server architecture pattern where the web interface communicates with a backend server that hosts the Qwen-Audio-Chat model.

```mermaid
flowchart TB
    subgraph "User Interface (Browser)"
        A["Web UI Frontend"] 
    end
    
    subgraph "Server (Python)"
        B["Gradio Web Server"]
        C["Model Controller"]
        D["Qwen-Audio-Chat Model"]
        E["Audio Processor"]
    end
    
    A <--> B
    B --> C
    C --> D
    C --> E
    E --> D
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
```

The Web UI demo is built using these key components:

1. **Frontend Interface**: Browser-based UI rendered by Gradio
2. **Gradio Web Server**: Handles HTTP requests and WebSocket communication
3. **Model Controller**: Manages model loading and inference requests
4. **Audio Processor**: Handles audio file loading, format conversion, and tokenization
5. **Qwen-Audio-Chat Model**: The core model that processes audio and text inputs and generates responses

Sources: [README.md:629-641](), [README_CN.md:641-653]()

## 5. User Interaction Flow

The following diagram illustrates how users interact with the Web UI demo and the flow of data through the system:

```mermaid
sequenceDiagram
    participant User
    participant UI as "Web UI"
    participant Server as "Gradio Server"
    participant Tokenizer as "Tokenizer"
    participant Model as "Qwen-Audio-Chat Model"
    
    User->>UI: Upload audio file or provide URL
    UI->>Server: Send audio file/URL
    Server->>Tokenizer: Process audio
    Note over Tokenizer: Convert audio to model input format
    Tokenizer->>Model: Send tokenized inputs
    Model->>Model: Generate response
    Model->>Tokenizer: Return generated tokens
    Tokenizer->>Server: Decode tokens to text
    Server->>UI: Display response
    User->>UI: Type follow-up question
    UI->>Server: Send text query + conversation history
    Server->>Tokenizer: Process text with history
    Tokenizer->>Model: Send tokenized inputs with context
    Model->>Model: Generate contextual response
    Model->>Tokenizer: Return generated tokens
    Tokenizer->>Server: Decode tokens to text
    Server->>UI: Display response
```

This interaction flow shows how the system maintains conversation history and context across multiple turns, allowing for natural follow-up questions about the audio content.

Sources: [README.md:515-528](), [README_CN.md:524-531]()

## 6. Demo Interface Components

The Web UI demo interface consists of several components that facilitate interaction with the Qwen-Audio-Chat model:

```mermaid
flowchart TB
    subgraph "Qwen-Audio Web UI"
        A["Audio Input Section"]
        B["Text Input Field"]
        C["Chat History Display"]
        D["Model Settings"]
        E["Submit Button"]
        F["Clear Button"]
    end
    
    A --> |"Processed Audio"| C
    B --> |"User Text"| C
    D --> |"Configuration"| A
    D --> |"Configuration"| B
    E --> |"Trigger Inference"| A
    E --> |"Trigger Inference"| B
    F --> |"Reset"| C
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Key interface components include:

1. **Audio Input Section**: Allows uploading audio files or recording directly
2. **Text Input Field**: For entering text queries or follow-up questions
3. **Chat History Display**: Shows the conversation history between user and model
4. **Model Settings**: Optional configurations for model behavior
5. **Submit Button**: Sends the current query to the model
6. **Clear Button**: Resets the conversation history

Sources: [README.md:629-641](), [README_CN.md:641-653]()

## 7. Audio Processing Pipeline

The demo includes a pipeline for processing audio files before they are sent to the model:

```mermaid
flowchart LR
    A["Audio File/URL"] --> B["Audio Loading"]
    B --> C["Format Conversion"]
    C --> D["from_list_format()"]
    D --> E["tokenizer.process_audio()"]
    E --> F["Model Input"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

This pipeline handles:

1. **Audio Loading**: Reading the audio file from disk or downloading from URL
2. **Format Conversion**: Converting to compatible format if necessary
3. **Input Formatting**: Using `from_list_format()` to prepare inputs for the model
4. **Audio Processing**: Using `tokenizer.process_audio()` to extract audio features
5. **Model Input Preparation**: Packaging processed audio into the format expected by the model

Sources: [README.md:516-523](), [README_CN.md:520-523]()

## 8. Model Loading and Inference

The demo loads the Qwen-Audio-Chat model and performs inference as follows:

```mermaid
flowchart TB
    subgraph "Model Initialization"
        A["AutoTokenizer.from_pretrained()"]
        B["AutoModelForCausalLM.from_pretrained()"]
    end
    
    subgraph "Inference Pipeline"
        C["tokenizer.from_list_format()"]
        D["model.chat()"]
        E["Response Generation"]
        F["History Management"]
    end
    
    A --> C
    B --> D
    C --> D
    D --> E
    D --> F
    F --> |"Next Turn"| D
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
```

Key functions in the model loading and inference process:

1. **AutoTokenizer.from_pretrained()**: Loads the tokenizer with trust_remote_code=True
2. **AutoModelForCausalLM.from_pretrained()**: Loads the model with appropriate precision settings
3. **tokenizer.from_list_format()**: Formats audio and text inputs for the model
4. **model.chat()**: Main interface for sending queries and getting responses
5. **History Management**: Maintains conversation state across multiple turns

Sources: [README.md:501-527](), [README_CN.md:505-531]()

## 9. Precision Options

The demo supports different precision options to accommodate various hardware configurations:

| Precision | Recommended Hardware | Memory Requirements | Configuration |
|-----------|---------------------|---------------------|---------------|
| Default (FP32) | CUDA GPU | ~24GB VRAM | device_map="cuda" |
| BF16 | A100, H100, RTX30XX, RTX40XX | Reduced VRAM usage | bf16=True |
| FP16 | V100, P100, T4 | Reduced VRAM usage | fp16=True |
| CPU | Any with sufficient RAM | ~32GB RAM | device_map="cpu" |

These options allow the demo to run on a variety of hardware setups, though performance and response time will vary accordingly.

Sources: [README.md:503-510](), [README_CN.md:507-514]()

## 10. Troubleshooting

If you encounter issues while running the Web UI demo, check the following:

1. **Missing Dependencies**: Ensure you've installed all required packages using both `requirements.txt` and `requirements_web_demo.txt`
2. **GPU Memory Issues**: If you receive CUDA out-of-memory errors, try using a lower precision option (FP16 or BF16)
3. **Audio Format Problems**: If audio isn't being recognized, check that the file format is supported (WAV, MP3, FLAC, etc.)
4. **FFmpeg Missing**: Ensure FFmpeg is installed on your system as it's required for audio processing
5. **Connection Errors**: If the UI fails to connect to the server, check that no other service is using the same port

For additional troubleshooting, check the [Troubleshooting FAQ](#8) section.

Sources: [README.md:644-646](), [README_CN.md:657-659](), [FAQ.md:1-56]()

## 11. Demo Capabilities and Examples

The Web UI demo showcases the following capabilities of the Qwen-Audio-Chat model:

| Task Type | Example Use Case |
|-----------|-----------------|
| Speech Recognition | Transcribing spoken content |
| Speech Translation | Translating speech to different languages |
| Sound Understanding | Identifying environmental sounds |
| Music Analysis | Describing musical characteristics |
| Multi-turn Conversation | Following up on audio content |
| Timestamp Recognition | Locating specific words or phrases in audio |

An example conversation flow might look like:

1. User uploads audio file of a person speaking
2. Model responds with a transcription of the speech
3. User asks "What language is being spoken?"
4. Model identifies the language
5. User asks about the emotional tone or specific content elements
6. Model provides appropriate analysis based on the audio

Sources: [README.md:515-527](), [README_CN.md:524-531]()

## 12. Implementation Details

The Web UI demo is implemented in the file `web_demo_audio.py`. The implementation likely uses:

1. **Gradio**: A popular library for creating web interfaces for machine learning models
2. **Transformers**: For loading and running the Qwen-Audio-Chat model
3. **FFmpeg**: For audio file processing

The demo integrates the core model functionality shown in the code snippets from the README files, including the `model.chat()` interface and conversation history management.

Sources: [README.md:629-641](), [README_CN.md:641-653](), [FAQ.md:26-28]()

---

# Page: Tutorial

# Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Scope

This tutorial provides step-by-step guidance for using Qwen-Audio-Chat to perform common audio understanding tasks. It covers the initialization process and demonstrates the model's capabilities across speech recognition, translation, environmental sound understanding, music analysis, multi-audio processing, and speech grounding (timestamp extraction).

For installation instructions, please refer to the [Installation Guide](#4). For comprehensive usage details beyond these tutorials, see the [Usage Guide](#5).

## Initialization

Before using Qwen-Audio-Chat for any audio understanding task, you must initialize the tokenizer and model:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

# Optional: Set seed for reproducible results
# torch.manual_seed(1234)

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)

model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                             device_map="cuda", 
                                             trust_remote_code=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-Audio-Chat", 
                                                          trust_remote_code=True)
```

The `tokenizer` is responsible for preprocessing audio-text mixed inputs, while the `model` handles the actual inference process.

Sources: [TUTORIAL.md:4-19]()

## General Workflow

The diagram below illustrates the typical workflow when using Qwen-Audio-Chat:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "tokenizer.from_list_format()"
    participant Model as "model.chat()"
    
    User->>Tokenizer: Create query with audio/text
    Note over Tokenizer: Process audio and tokenize input
    Tokenizer->>Model: Pass tokenized query
    Note over Model: Generate response
    Model->>User: Return response and history
    
    User->>Tokenizer: Create follow-up query
    Tokenizer->>Model: Pass query + previous history
    Note over Model: Generate contextualized response
    Model->>User: Return updated response and history
```

This workflow demonstrates how the system maintains conversation context across multiple turns.

Sources: [TUTORIAL.md:22-62]()

## Audio Understanding Tasks

Qwen-Audio-Chat can perform various audio understanding tasks. The diagram below shows the main task categories and their relationship to the model's processing pipeline:

```mermaid
flowchart TD
    AudioInput["Audio Input"]
    TextInput["Text Input (Query)"]
    
    subgraph "Input Processing"
        AudioInput --> Tokenizer["tokenizer.from_list_format()"]
        TextInput --> Tokenizer
    end
    
    subgraph "Model Processing"
        Tokenizer --> ModelChat["model.chat()"]
    end
    
    subgraph "Task Categories"
        ModelChat --> SpeechRec["Speech Recognition<br>& Translation"]
        ModelChat --> SoundUnderstand["Sound Understanding<br>& Scene Recognition"]
        ModelChat --> MusicAnalysis["Music Analysis"]
        ModelChat --> MultiAudio["Multi-Audio<br>Processing"]
        ModelChat --> SpeechGrounding["Speech Grounding<br>(Timestamp Extraction)"]
    end
    
    SpeechRec --> Output["Text Response"]
    SoundUnderstand --> Output
    MusicAnalysis --> Output
    MultiAudio --> Output
    SpeechGrounding --> Output
```

Let's explore each of these capabilities with practical examples.

Sources: [TUTORIAL.md:22-285]()

## Speech Recognition and Translation

Qwen-Audio-Chat can transcribe speech from audio files in multiple languages and provide translations.

### Basic Speech Recognition

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_audio_file.flac'},
    {'text': 'what is that sound?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Example output:
```
The sound is of a man speaking, in English, saying, "mister quilter is the apostle of the middle classes and we are glad to welcome his gospel".
```

### Multilingual Support

Qwen-Audio-Chat supports speech recognition in:
- English
- Chinese (including dialects)
- Japanese
- Korean
- German
- Spanish
- Italian

Example with Spanish audio:
```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_spanish_audio.mp3'},
    {'text': 'Recognize the speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:64-113]()

## Sound Understanding and Scene Recognition

Qwen-Audio-Chat can identify and analyze environmental sounds, providing context and recommendations.

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_sound_file.mp3'},
    {'text': 'What is it?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

For sounds like breaking glass, the model can provide situational suggestions:

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_breaking_glass.mp3'},
    {'text': 'Recognize the sound information and assume that the sound is happening around the user. Please provide the user with some handling suggestions.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:115-154]()

## Music Analysis

Qwen-Audio-Chat can analyze music, identify instruments, and provide detailed appreciation and recommendations.

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_music_file.wav'},
    {'text': 'what is the instrument?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

For more detailed analysis:

```python
response, history = model.chat(
    tokenizer, 
    query="Describe the music in detail and give me some recommendations for similar music.", 
    history=history
)
print(response)
```

Sources: [TUTORIAL.md:155-185]()

## Multi-Audio Processing

A unique feature of Qwen-Audio-Chat is its ability to process multiple audio inputs in a single query.

```mermaid
flowchart LR
    Audio1["First Audio"]
    Audio2["Second Audio"]
    Query["Text Query"]
    
    Audio1 --> Tokenizer["tokenizer.from_list_format()"]
    Audio2 --> Tokenizer
    Query --> Tokenizer
    
    Tokenizer --> ModelChat["model.chat()"]
    ModelChat --> Response["Comparative Analysis/Response"]
```

### Comparing Emotional Tones

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_first_audio.wav'},
    {'audio': 'path_to_second_audio.wav'},
    {'text': 'Is there any difference in the emotions of these two audio?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

### Creative Content Generation

You can provide different types of audio and ask the model to create content based on them:

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_glass_breaking.mp3'},
    {'audio': 'path_to_speech.wav'},
    {'text': 'based on these two audio, write a story'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:186-237]()

## Speech Grounding

Qwen-Audio-Chat can locate specific words or phrases within audio and provide their timestamp information.

### Finding Specific Words

```python
query = tokenizer.from_list_format([
    {'audio': 'path_to_speech_file.wav'},
    {'text': 'Find the word "companionless"'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Example output:
```
The word "companionless" starts at <|6.28|> seconds and ends at <|7.15|> seconds.
```

### Semantic Grounding

You can also ask the model to locate words based on semantic understanding:

```python
query = tokenizer.from_list_format([
    {'text': 'find the person name'},
])
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

Example output:
```
The person name "shelley's" is mentioned. "shelley's" starts at <|3.79|> seconds and ends at <|4.33|> seconds.
```

Verification can be done with ffmpeg:
```bash
ffmpeg -i input_audio.wav -ss 3.79 -to 4.33 output_segment.wav
```

Sources: [TUTORIAL.md:238-285]()

## Task Capabilities Table

The following table summarizes the audio understanding tasks that Qwen-Audio-Chat can perform:

| Task Type | Description | Example Query |
|-----------|-------------|---------------|
| Speech Recognition | Transcribe spoken content | "Recognize the speech" |
| Speech Translation | Translate spoken content | "Translate this speech to English" |
| Emotion Analysis | Identify emotional tone | "What is the speaker's emotion?" |
| Environmental Sound Recognition | Identify sounds in the environment | "What is this sound?" |
| Contextual Recommendations | Provide suggestions based on sounds | "What should I do if I hear this sound?" |
| Music Instrument Identification | Identify musical instruments | "What instrument is playing?" |
| Music Analysis | Analyze musical characteristics | "Describe this music in detail" |
| Multi-Audio Comparison | Compare different audio inputs | "What's the difference between these sounds?" |
| Timestamp Extraction | Find specific words in audio | "Find the start time of the word X" |
| Semantic Grounding | Find elements by meaning | "Find the person name in this audio" |
| Creative Content Generation | Create content based on audio cues | "Write a story based on these sounds" |

Sources: [TUTORIAL.md:1-285](), [TUTORIAL_zh.md:1-286]()

The tutorials presented here demonstrate the fundamental capabilities of Qwen-Audio-Chat. For more specific use cases, refer to the dedicated tutorial pages for [Speech Recognition and Translation](#6.1), [Sound Understanding and Scene Recognition](#6.2), [Music Analysis](#6.3), [Multi-Audio Processing](#6.4), and [Speech Grounding](#6.5).

---

# Page: Speech Recognition and Translation

# Speech Recognition and Translation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Scope

This document provides comprehensive information about using Qwen-Audio for speech recognition and translation tasks. It covers the underlying mechanisms, supported languages, and practical examples for implementing these capabilities. For information about sound understanding and scene recognition, see [Sound Understanding and Scene Recognition](#6.2). For music analysis capabilities, see [Music Analysis](#6.3).

## Speech Recognition Capabilities

Qwen-Audio provides robust speech recognition across multiple languages and dialects. The model can accurately transcribe spoken content while also identifying speaker characteristics and language information.

```mermaid
flowchart LR
    A["Audio Input"] --> B["Audio Encoder"]
    B --> C["Audio Representation"]
    C --> D["Language Model"]
    D --> E["Text Output"]
    
    subgraph "Speech Recognition Pipeline"
        B
        C
        D
    end
```

Sources: [TUTORIAL.md:22-44](). [TUTORIAL_zh.md:22-44]()

### Supported Languages

Qwen-Audio supports speech recognition in the following languages:
- Chinese (including regional dialects like Southwestern Mandarin)
- English
- Japanese
- Korean
- German
- Spanish
- Italian

The model automatically detects the language being spoken and provides appropriate transcription. It can also identify specific dialects, such as in the case of Chinese regional varieties.

```mermaid
graph TD
    subgraph "Language Detection & Recognition"
        A["Audio Input"] --> B["Language Detection"]
        B --> C["Language-Specific Processing"]
        C --> D["Transcription Output"]
    end
    
    subgraph "Supported Languages"
        E["Chinese"] 
        F["English"]
        G["Japanese"]
        H["Korean"]
        I["German"]
        J["Spanish"]
        K["Italian"]
    end
    
    B --- E & F & G & H & I & J & K
```

Sources: [TUTORIAL.md:64-114](). [TUTORIAL_zh.md:64-114]()

## Speech Translation

Qwen-Audio can translate spoken content from one language to another. The model first recognizes the speech in the source language and then translates it to the target language.

```mermaid
flowchart LR
    A["Audio Input"] --> B["Audio Encoder"]
    B --> C["Source Language Recognition"]
    C --> D["Source Text Representation"]
    D --> E["Translation Processing"]
    E --> F["Target Language Text"]
    
    subgraph "Speech Translation Pipeline"
        B
        C
        D
        E
    end
```

Sources: [TUTORIAL.md:64-82](). [TUTORIAL_zh.md:64-82]()

## Implementation Process

### Basic Usage Flow

To implement speech recognition and translation with Qwen-Audio, you follow this general process:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Tokenizer" as T
    participant "Model" as M
    
    U->>T: Audio file + query
    T->>T: Process audio input
    T->>M: Tokenized audio + text
    M->>M: Process through model
    M->>T: Generated tokens
    T->>U: Decoded text response
```

Sources: [TUTORIAL.md:4-19](). [TUTORIAL_zh.md:4-19]()

### Code Implementation

The implementation requires initializing the tokenizer and model, then using them to process audio inputs:

1. **Initialization**:
   - Initialize the tokenizer and model from the pre-trained Qwen-Audio-Chat
   - Set up the generation configuration

2. **Processing**:
   - Format the query with audio input using the tokenizer
   - Pass the tokenized input to the model
   - Retrieve and decode the response

3. **Multi-turn Interaction**:
   - Maintain conversation history for context-aware processing

Sources: [TUTORIAL.md:4-19](). [TUTORIAL_zh.md:4-19]()

## Speech Recognition Examples

### Basic Speech Recognition

To perform basic speech recognition on an audio file:

1. Format the query with the audio file and recognition instruction
2. Process through the model
3. Retrieve the transcribed text

The model will return not just the transcribed text but also additional information such as the speaker's gender, language, and emotional tone when detectable.

Sources: [TUTORIAL.md:22-44](). [TUTORIAL_zh.md:22-44]()

### Multi-language Recognition

Qwen-Audio automatically detects and processes multiple languages. For example, when processing Spanish audio:

```
The speech is of a man speaking, in Spanish, saying, "Bueno, también podemos considerar algunas actividades divertidas como los deportes acuáticos."
```

For Chinese dialects, the model can identify regional variations:

```
The speech is of a man speaking, in Southwestern Mandarin, saying, "对了我还想提议我们可以租一些自行车骑行一下既锻炼身体又心情愉悦"
```

Sources: [TUTORIAL.md:64-114](). [TUTORIAL_zh.md:64-114]()

## Speech Grounding

A unique capability of Qwen-Audio is speech grounding, which can locate specific words or phrases within the audio with precise timestamps.

```mermaid
flowchart TD
    A["Audio Input"] --> B["Speech Recognition"]
    B --> C["Text Representation"]
    C --> D["Word-Level Alignment"]
    D --> E["Timestamp Generation"]
    
    subgraph "Speech Grounding Process"
        B
        C
        D
        E
    end
    
    F["User Query: Find word/phrase"] --> D
```

When asked to locate a specific word or phrase, the model provides the start and end timestamps:

```
The word "companionless" starts at 6.28 seconds and ends at 7.15 seconds.
```

The model can also use semantic understanding to locate elements like person names:

```
The person name "shelley's" is mentioned. "shelley's" starts at 3.79 seconds and ends at 4.33 seconds.
```

Sources: [TUTORIAL.md:237-284](). [TUTORIAL_zh.md:239-285]()

## Advanced Usage

### Multi-turn Conversations

Qwen-Audio supports multi-turn conversations about audio content, maintaining context between interactions:

```mermaid
sequenceDiagram
    participant "User" as U
    participant "Tokenizer" as T
    participant "Model" as M
    
    Note over U,M: First interaction
    U->>T: Audio file + initial query
    T->>M: Tokenized input
    M->>U: Response
    
    Note over U,M: Follow-up question (with history)
    U->>T: Follow-up query
    T->>M: Tokenized input + history
    M->>U: Contextual response
```

This allows for progressive exploration of audio content, such as first requesting speech recognition and then asking for specific details like timestamps of particular words.

Sources: [TUTORIAL.md:45-62](). [TUTORIAL_zh.md:45-62]()

### Implementation Example

A complete workflow for speech recognition followed by timestamp location:

1. First interaction - Recognize speech content:
```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.wav'},
    {'text': 'Recognize the speech'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

2. Follow-up - Find specific word timestamp:
```python
query = tokenizer.from_list_format([
    {'text': 'Find the word "example"'},
])
response, history = model.chat(tokenizer, query=query, history=history)
```

Sources: [TUTORIAL.md:237-284](). [TUTORIAL_zh.md:239-285]()

## Technical Implementation Details

The speech recognition and translation capabilities are implemented through the integration of:

1. **Audio Encoder**: Adapted from Whisper-large-v2, processes audio inputs into representations
2. **Language Model**: Adapted from Qwen-7B, interprets audio representations and generates text

The system uses a multi-task learning framework that allows for knowledge sharing between related tasks while reducing interference between different tasks.

Sources: [TUTORIAL.md:1-3](). [TUTORIAL_zh.md:1-3]()

## Verification and Validation

After receiving timestamp information from the model, you can verify the results using external tools like ffmpeg:

```
ffmpeg -i input.wav -ss start_time -to end_time output_segment.wav
```

This extracts the specified segment from the audio file, allowing you to confirm that the model has correctly identified the location of words or phrases.

Sources: [TUTORIAL.md:258-265](). [TUTORIAL_zh.md:258-267]()

## Summary

Qwen-Audio provides comprehensive speech recognition and translation capabilities, supporting multiple languages and dialects. The system can not only transcribe spoken content but also provide rich contextual information about the speech, including speaker characteristics and emotional tone. The speech grounding feature provides precise word-level timestamps, enabling detailed audio analysis and processing.

---

# Page: Sound Understanding and Scene Recognition

# Sound Understanding and Scene Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Scope

This document covers how to use Qwen-Audio for environmental sound understanding and scene recognition tasks. These capabilities allow the model to identify non-speech audio (such as breaking glass, animal sounds, or mechanical noises) and understand the context or scene in which these sounds occur. For speech-specific tasks, see [Speech Recognition and Translation](#6.1), and for music-specific analysis, see [Music Analysis](#6.3).

Sources: [TUTORIAL.md:115-154]()

## Technical Approach to Sound Understanding

Qwen-Audio leverages its multi-task learning framework to process and understand environmental sounds beyond human speech and music. The system processes audio through an audio encoder (derived from Whisper-large-v2) and then uses a language model (based on Qwen-7B) to interpret the encoded audio representation.

```mermaid
flowchart LR
    A["Audio Input\n(Environmental Sounds)"] --> B["Audio Encoder\n(Whisper-based)"]
    B --> C["Encoded Audio\nRepresentation"]
    C --> D["Language Model\n(Qwen-7B)"]
    D --> E["Sound Classification"]
    D --> F["Scene Recognition"]
    D --> G["Context Understanding"]
    D --> H["Reasoning & Suggestions"]
```

Sources: [TUTORIAL.md:115-154]()

## Sound Understanding Capabilities

Qwen-Audio can recognize and classify various types of environmental sounds, including:

- Natural sounds (animal noises, weather sounds)
- Human-made sounds (glass breaking, mechanical noises)
- Ambient sounds (traffic, crowds, background noise)

The model goes beyond simple classification by providing detailed descriptions and contextual understanding of the sounds it processes.

```mermaid
flowchart TD
    subgraph "Sound Understanding Pipeline"
        A["Raw Audio Input"] --> B["Feature Extraction"]
        B --> C["Sound Classification"]
        C --> D["Detailed Description"]
        D --> E["Contextual Understanding"]
    end
    
    subgraph "Example Sound Categories"
        F["Natural Sounds"] --> F1["Animal Noises"]
        F --> F2["Weather Sounds"]
        F --> F3["Environmental Sounds"]
        
        G["Human-made Sounds"] --> G1["Breaking Objects"]
        G --> G2["Tools & Machines"]
        G --> G3["Household Sounds"]
        
        H["Ambient Sounds"] --> H1["Traffic"]
        H --> H2["Crowds"]
        H --> H3["Background Noise"]
    end
```

Sources: [TUTORIAL.md:115-132]()

## Scene Recognition and Reasoning

Beyond identifying individual sounds, Qwen-Audio can perform complex scene recognition and reasoning, including:

1. **Context Determination**: Understanding the environment where the sound might occur
2. **Event Inference**: Deducing what events might have caused the sound
3. **Situational Assessment**: Evaluating potential safety concerns or implications
4. **Response Generation**: Providing appropriate suggestions or actions

The model can combine its sound understanding capabilities with its broader knowledge to provide useful insights and recommendations.

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer
    participant Model
    
    User->>Tokenizer: Send environmental audio
    Tokenizer->>Tokenizer: process_audio(audio_path)
    Tokenizer->>Model: Tokenized audio input
    Model->>Model: Identify sound
    Model->>Model: Analyze context
    Model->>Model: Generate assessment
    Model->>Model: Formulate suggestions
    Model->>Tokenizer: Generated response tokens
    Tokenizer->>User: Decoded detailed response
```

Sources: [TUTORIAL.md:133-154]()

## Usage Examples

### Basic Sound Identification

To identify environmental sounds with Qwen-Audio:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/sound_file.mp3'},
    {'text': 'What is this sound?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

### Scene Analysis and Reasoning

For more advanced scene analysis and reasoning:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/sound_file.mp3'},
    {'text': 'Recognize the sound information and assume that the sound is happening around the user. Please provide the user with some handling suggestions.'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

### Practical Example: Glass Breaking Sound

When processing a glass breaking sound, Qwen-Audio can:

1. Identify the sound: "This is a sound effect of breaking glass."
2. Provide contextual suggestions:
   - Assess the situation
   - Check for injuries
   - Safely clean up the broken glass
   - Take preventative measures

This demonstrates the model's ability to not only recognize sounds but also to provide practical, contextual responses.

Sources: [TUTORIAL.md:115-154]()

## Integration with Multi-Audio Processing

Qwen-Audio can process multiple audio inputs in a single query, allowing for more complex scene understanding. For example, you could combine environmental sounds with speech or other sounds to create a more complete picture of a scene.

```mermaid
graph TD
    subgraph "Multi-Audio Processing"
        A1["Environmental Sound\n(e.g., glass breaking)"] --> B["Tokenizer"]
        A2["Speech or Other Sound\n(e.g., person asking if you're okay)"] --> B
        B --> C["Model"]
        C --> D["Integrated Scene Understanding"]
        D --> E["Narrative Generation"]
    end
```

For more information on processing multiple audio inputs, see [Multi-Audio Processing](#6.4).

Sources: [TUTORIAL.md:187-237]()

## Common Use Cases

| Use Case | Description | Example Prompt |
|----------|-------------|----------------|
| Emergency Detection | Identifying sounds that might indicate an emergency | "What is this sound and is it cause for concern?" |
| Environmental Monitoring | Analyzing ambient sounds to understand surroundings | "Describe the environment based on these sounds." |
| Safety Recommendations | Providing guidance based on identified sounds | "What should I do if I hear this sound?" |
| Scene Description | Generating detailed descriptions of scenes based on audio | "Paint a picture of what might be happening based on this sound." |
| Sound-based Storytelling | Creating narratives inspired by environmental sounds | "Tell a story based on these sounds." |

Sources: [TUTORIAL.md:133-154](), [TUTORIAL.md:208-237]()

## Technical Implementation Notes

When processing environmental sounds, Qwen-Audio uses the same underlying architecture as for speech and music processing, but with specialized understanding of non-speech acoustic features. The model has been trained on a diverse range of environmental sounds to enable accurate recognition and contextual understanding.

The processing pipeline consists of:

1. Audio encoding via the Whisper-derived encoder
2. Feature extraction focused on environmental sound characteristics
3. Classification and contextual understanding via the language model
4. Generation of descriptive and actionable responses

By leveraging its multi-task learning framework, Qwen-Audio can effectively transfer knowledge between different types of audio processing tasks while maintaining high performance on environmental sound understanding.

Sources: [TUTORIAL.md:115-154]()

---

# Page: Music Analysis

# Music Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Scope

This document provides technical documentation on how to use Qwen-Audio for music analysis tasks. Qwen-Audio can identify musical instruments, analyze musical style and characteristics, and provide recommendations for similar music. For other audio understanding capabilities like speech recognition and environmental sound analysis, see [Speech Recognition and Translation](#6.1) and [Sound Understanding and Scene Recognition](#6.2).

## System Architecture

Music analysis is one of the specialized tasks handled by Qwen-Audio's multi-task learning framework. Below is a diagram showing how music analysis fits into the overall audio processing pipeline:

```mermaid
flowchart LR
    A["Audio Input (Music)"] --> B["Audio Encoder (Whisper-based)"]
    B --> C["Encoded Audio Representation"]
    C --> D["Language Model (Qwen-7B)"]
    E["Text Query (e.g., 'What instrument is this?')"] --> D
    D --> F["Music Analysis Output"]
    
    subgraph "Music Analysis Tasks"
        F --> G["Instrument Identification"]
        F --> H["Style Analysis"]
        F --> I["Music Recommendation"]
        F --> J["Tempo/Mood Recognition"]
    end
```

Sources: [TUTORIAL.md:155-184]()

## Music Analysis Capabilities

Qwen-Audio can perform several types of music analysis tasks:

| Capability | Description |
|------------|-------------|
| Instrument Identification | Recognizes musical instruments present in the audio |
| Style Analysis | Analyzes the musical style, period, and genre |
| Tempo and Mood Analysis | Determines the tempo (speed) and emotional qualities of the music |
| Similarity Recommendations | Suggests similar music or composers based on the analyzed piece |

These capabilities are enabled by the model's multi-task learning framework that allows knowledge sharing between related audio understanding tasks.

Sources: [TUTORIAL.md:155-184]()

## Usage Example

### Basic Music Analysis

Here's a simple example of how to use Qwen-Audio-Chat for music analysis:

```mermaid
sequenceDiagram
    participant User
    participant Tokenizer as "tokenizer.from_list_format"
    participant Model as "model.chat"
    
    User->>Tokenizer: Send music file and query
    Tokenizer->>Tokenizer: Process audio input
    Tokenizer->>Model: Send tokenized input
    Model->>Model: Analyze music
    Model->>User: Return analysis results
```

First, initialize the model and tokenizer:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)
```

Then, to identify the instrument in a music file:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/music/file.wav'},
    {'text': 'what is the instrument'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:157-170]()

### Detailed Music Analysis and Recommendations

For a more comprehensive analysis and music recommendations:

```python
# Using the history from previous interaction
response, history = model.chat(tokenizer, 
                             query="Describe the music in detail and give me some recommendations for similar music.", 
                             history=history)
print(response)
```

The model will provide a detailed analysis of the music's characteristics (style, tempo, mood) and recommend similar pieces or composers.

Sources: [TUTORIAL.md:172-184]()

## Internal Processing Workflow

The following diagram illustrates how music analysis is processed internally:

```mermaid
flowchart TD
    A["Music Audio Input"] --> B["Audio Encoder (Whisper-large-v2)"]
    B --> C["Audio Feature Extraction"]
    C --> D["Audio Token Representation"]
    D --> E["Qwen-7B Language Model"]
    F["Text Query"] --> G["Text Tokenization"]
    G --> E
    E --> H["Response Generation"]
    H --> I["Music Analysis Output"]
    
    subgraph "Music Feature Processing"
        C --> J["Frequency Analysis"]
        C --> K["Temporal Pattern Recognition"]
        C --> L["Instrument Signature Detection"]
    end
```

When a music file is submitted for analysis, the system:

1. Processes the raw audio through the audio encoder (derived from Whisper-large-v2)
2. Extracts relevant musical features
3. Combines this representation with the tokenized text query
4. Runs the combined input through the language model to generate an analysis

Sources: [TUTORIAL.md:157-184]()

## Example Outputs

Here are examples of the types of responses you might receive for different music analysis queries:

| Query | Example Response |
|-------|------------------|
| "what is the instrument" | "The instrument is the piano." |
| "Describe the music in detail" | "The music is a solo piano piece. It is playful and humorous, with a fast tempo and a light, bouncy feel. The melody is simple and catchy, with a repetitive theme that is varied and developed throughout the piece. The style is classical, with a strong emphasis on the solo piano as the primary instrument." |
| "Recommend similar music" | "Similar music to this piece might include the solo piano works of Frederic Chopin, Johannes Brahms, and Ludwig van Beethoven. Other classical composers who wrote humorous and playful solo piano pieces include Franz Schubert and Robert Schumann. For contemporary solo piano music with a similar feel, composers such as Max Richter and Olafur Arnalds might be worth exploring." |

Sources: [TUTORIAL.md:168-184]()

## Best Practices and Limitations

### Best Practices

1. **Quality of Audio**: Use high-quality audio files for more accurate analysis
2. **Specific Queries**: Start with specific questions (instrument identification) before moving to broader analysis
3. **Contextual Follow-ups**: Leverage the conversation history for more coherent multi-turn interactions
4. **Audio Length**: For optimal results, use music segments of 10-30 seconds

### Limitations

1. The system may have difficulty analyzing complex orchestral pieces with many instruments
2. Very genre-specific or culturally specific music may receive less detailed analysis
3. The system performs best with Western classical and popular music genres
4. Non-mainstream instruments may be misidentified or described generically

## Integration with Other Audio Tasks

Qwen-Audio's music analysis can be combined with other audio understanding capabilities:

```mermaid
flowchart LR
    A["Qwen-Audio-Chat"] --> B["Music Analysis"]
    A --> C["Speech Recognition"]
    A --> D["Sound Understanding"]
    
    B <-.-> C
    B <-.-> D
    C <-.-> D
    
    subgraph "Multi-Modal Applications"
        E["Film Soundtrack Analysis"]
        F["Live Performance Analysis"]
        G["Audio Production Tools"]
    end
    
    B --> E
    C --> E
    B --> F
    C --> F
    B --> G
    D --> G
```

This integrated approach allows for applications that span multiple audio domains, such as analyzing music with vocals, film soundtracks, or live performances containing both speech and music.

Sources: [TUTORIAL.md:187-237]()

---

# Page: Multi-Audio Processing

# Multi-Audio Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



Multi-Audio Processing in Qwen-Audio enables the model to process and analyze multiple audio inputs within a single query. This capability allows for comparative analysis between different audio samples, cross-audio reasoning, and content generation based on multiple audio sources.

For information about processing a single audio input, see [Speech Recognition and Translation](#6.1). For details on how to extract timestamps from audio, see [Speech Grounding](#6.5).

## Technical Overview

Qwen-Audio's multi-audio processing capability is implemented through the tokenizer's ability to handle multiple audio files in a single list-based input format. When multiple audio files are provided in a query, each is processed independently and then combined into a unified token sequence for the language model to analyze.

### Multi-Audio Processing Flow

```mermaid
flowchart TD
    A["Audio Input 1"] --> |"tokenizer.process_audio()"| C["Tokenized Audio 1"]
    B["Audio Input 2"] --> |"tokenizer.process_audio()"| D["Tokenized Audio 2"]
    C --> E["Combined Token Sequence"]
    D --> E
    F["Text Query"] --> |"tokenizer.tokenize()"| G["Tokenized Text"]
    G --> E
    E --> H["model.chat()"]
    H --> I["Response Generation"]
```

Sources: [TUTORIAL.md:194-201](), [TUTORIAL.md:215-221]()

## Input Structure

The multi-audio input structure leverages the `from_list_format` method of the `AutoTokenizer` class. This method accepts a list of dictionary items, where each dictionary can specify either an audio file path or text content.

### Input Format Structure

```mermaid
classDiagram
    class "AutoTokenizer" {
        +from_list_format(items: List[Dict])
        +process_audio(audio_path: String)
    }
    
    class "InputItem" {
        +audio: String
        +text: String
    }
    
    class "AutoModelForCausalLM" {
        +chat(tokenizer, query, history)
    }
    
    "AutoTokenizer" --> "InputItem" : processes
    "AutoModelForCausalLM" -- "AutoTokenizer" : uses for input processing
```

Sources: [TUTORIAL.md:30-33](), [TUTORIAL.md:194-199](), [TUTORIAL.md:215-219]()

## Using Multi-Audio Processing

To process multiple audio inputs in a single query, use the following pattern:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/first_audio.wav'},
    {'audio': 'path/to/second_audio.wav'},
    {'text': 'Query about the audio files'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

The system processes this query as follows:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "tokenizer" as AutoTokenizer
    participant "model" as AutoModelForCausalLM
    
    User->>AutoTokenizer: from_list_format([{'audio': path1}, {'audio': path2}, {'text': query}])
    AutoTokenizer->>AutoTokenizer: process_audio(path1)
    AutoTokenizer->>AutoTokenizer: process_audio(path2)
    AutoTokenizer->>AutoTokenizer: tokenize(query)
    AutoTokenizer->>AutoModelForCausalLM: Processed tokens
    AutoModelForCausalLM->>AutoModelForCausalLM: Process combined input
    AutoModelForCausalLM->>User: Response text
```

Sources: [TUTORIAL.md:194-201](), [TUTORIAL.md:215-221]()

## Use Cases

### Emotion Comparison

A key application is comparing emotional tones in different audio clips containing the same verbal content:

```python
query = tokenizer.from_list_format([
    {'audio': 'assets/audio/你没事吧-轻松.wav'},  # "Are you okay?" with a happy tone
    {'audio': 'assets/audio/你没事吧-消极.wav'},  # "Are you okay?" with a sad tone
    {'text': 'Is there any difference in the emotions of these two audio?'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

Example response:
> Based on the voice, it sounds like this person is happy in the first audio, but sad in the second audio.

Sources: [TUTORIAL.md:194-206]()

### Cross-Modal Content Generation

Multi-audio processing enables creative content generation based on different types of audio inputs:

```python
query = tokenizer.from_list_format([
    {'audio': 'assets/audio/glass-breaking-151256.mp3'},  # Glass breaking sound
    {'audio': 'assets/audio/你没事吧-轻松.wav'},  # "Are you okay?" spoken phrase
    {'text': 'based on these two audio, write a story'},
])
response, history = model.chat(tokenizer, query=query, history=None)
```

The model can generate a narrative that integrates both the sound effect and the spoken phrase into a coherent story.

Sources: [TUTORIAL.md:215-237]()

## Using with Conversation History

Like single-audio queries, multi-audio processing can be integrated with conversation history to enable multi-turn interactions that reference previously analyzed audio:

```python
# First turn with multiple audio inputs
query1 = tokenizer.from_list_format([
    {'audio': 'path/to/first_audio.wav'},
    {'audio': 'path/to/second_audio.wav'},
    {'text': 'Initial query about the audio files'},
])
response1, history = model.chat(tokenizer, query=query1, history=None)

# Follow-up question referencing the audio inputs
query2 = tokenizer.from_list_format([
    {'text': 'Follow-up question about the audio from previous turn'},
])
response2, history = model.chat(tokenizer, query=query2, history=history)
```

Sources: [TUTORIAL.md:46-54]()

## Technical Considerations

When using multi-audio processing, consider these technical aspects:

1. **Processing Resources**: Processing multiple audio files requires more computational resources and may increase inference time
2. **Input Order**: The order of audio inputs in the list may affect how the model interprets their relationships
3. **Audio Formats**: The system supports standard audio formats (WAV, MP3, FLAC) as demonstrated in the examples
4. **Audio Length**: Very long audio files may consume significant portions of the model's context window

Sources: [TUTORIAL.md:188-206](), [TUTORIAL.md:208-237]()

## Summary

Multi-Audio Processing extends Qwen-Audio's capabilities by enabling the simultaneous analysis of multiple audio inputs. This feature maintains the same interface used for single audio processing while providing additional functionality for comparative analysis, cross-audio reasoning, and creative content generation based on multiple audio sources.

Sources: [TUTORIAL.md:187-237]()

---

# Page: Speech Grounding

# Speech Grounding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [TUTORIAL.md](TUTORIAL.md)
- [TUTORIAL_zh.md](TUTORIAL_zh.md)

</details>



## Purpose and Overview

Speech grounding refers to the ability of the Qwen-Audio models to locate specific words or phrases within audio files and provide precise timestamps for their occurrence. This feature allows users to find exactly when certain words were spoken in an audio recording, either by specifying exact words or through semantic queries (such as finding person names or specific concepts mentioned in the speech).

For other audio understanding capabilities such as speech recognition or translation, see [Speech Recognition and Translation](#6.1).

Sources: [TUTORIAL.md:237-283](), [TUTORIAL_zh.md:239-284]()

## How Speech Grounding Works

Speech grounding in Qwen-Audio works by processing the audio input through the model's understanding of both audio content and the requested search terms. The model analyzes the audio and identifies the temporal locations of specified words or phrases, returning precise timestamp information in the format `<|start_time|>` to `<|end_time|>` seconds.

```mermaid
flowchart LR
    A["Audio Input"] --> B["Audio Encoder"]
    B --> C["Encoded Audio Representation"]
    D["Search Query"] --> E["Query Understanding"]
    C --> F["Timestamp Localization"]
    E --> F
    F --> G["Timestamp Output\n<|start_time|> to <|end_time|>"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [TUTORIAL.md:237-257](), [TUTORIAL_zh.md:239-258]()

## Types of Speech Grounding

Qwen-Audio supports two primary types of speech grounding:

1. **Explicit Word Matching**: Locating specific words or phrases directly mentioned in the query
2. **Semantic Grounding**: Finding elements based on their semantic meaning (e.g., person names, concepts, or entities)

```mermaid
graph TD
    A["Speech Grounding Capabilities"] --> B["Explicit Word Matching"]
    A --> C["Semantic Grounding"]
    
    B --> D["Find exact word: 'companionless'"]
    C --> E["Find semantic concept: 'person name'"]
    
    D --> F["Word-level timestamp: <|6.28|> to <|7.15|>"]
    E --> G["Semantic match: 'shelley's' at <|3.79|> to <|4.33|>"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

Sources: [TUTORIAL.md:246-278](), [TUTORIAL_zh.md:247-280]()

## Using Speech Grounding

### Basic Usage

To use speech grounding with Qwen-Audio, you first need to initialize the model and tokenizer as follows:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from transformers.generation import GenerationConfig

tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained("Qwen/Qwen-Audio-Chat", device_map="cuda", trust_remote_code=True).eval()
model.generation_config = GenerationConfig.from_pretrained("Qwen/Qwen-Audio-Chat", trust_remote_code=True)
```

Once initialized, you can use the model for speech grounding by providing an audio file and a query specifying what you want to locate:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.wav'},
    {'text': 'Find the word "example"'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

Sources: [TUTORIAL.md:4-19](), [TUTORIAL.md:246-253](), [TUTORIAL_zh.md:4-19](), [TUTORIAL_zh.md:247-253]()

### Finding Exact Words

To locate a specific word or phrase in the audio, simply specify it in your query:

```python
query = tokenizer.from_list_format([
    {'audio': 'path/to/audio.wav'},
    {'text': 'Find the word "companionless"'},
])
response, history = model.chat(tokenizer, query=query, history=None)
print(response)
```

The model will return a response with the start and end timestamps:

```
The word "companionless" starts at <|6.28|> seconds and ends at <|7.15|> seconds.
```

Sources: [TUTORIAL.md:246-257](), [TUTORIAL_zh.md:247-258]()

### Semantic Grounding

For semantic grounding, you can ask the model to find elements based on their meaning or category:

```python
query = tokenizer.from_list_format([
    {'text': 'find the person name'},
])
response, history = model.chat(tokenizer, query=query, history=history)
print(response)
```

The model will identify relevant semantic matches and return timestamps:

```
The person name "shelley's" is mentioned. "shelley's" starts at <|3.79|> seconds and ends at <|4.33|> seconds.
```

Sources: [TUTORIAL.md:269-278](), [TUTORIAL_zh.md:269-280]()

## Multi-turn Grounding in Conversations

Speech grounding can be used in multi-turn conversations, where you first provide an audio file and then ask multiple grounding-related questions about the same audio. This is useful for exploring different aspects of the audio content.

```mermaid
sequenceDiagram
    participant User
    participant Qwen_Audio_Chat as "Qwen-Audio-Chat"
    
    User->>Qwen_Audio_Chat: Submit audio + initial query
    Qwen_Audio_Chat->>User: Response with timestamps
    
    User->>Qwen_Audio_Chat: Follow-up semantic query
    Note right of Qwen_Audio_Chat: Model retains audio context
    Qwen_Audio_Chat->>User: Additional timestamp information
    
    User->>Qwen_Audio_Chat: Ask for other elements
    Qwen_Audio_Chat->>User: Further timestamp details
```

Example of a multi-turn conversation:

1. First turn: Upload audio and ask about a specific word
2. Second turn: Ask about a person name in the same audio
3. Third turn: Ask about another semantic element

When continuing the conversation, ensure you pass the previous conversation history:

```python
response, history = model.chat(tokenizer, query=new_query, history=history)
```

Sources: [TUTORIAL.md:269-278](), [TUTORIAL_zh.md:269-280]()

## Verifying Grounding Results

You can verify the accuracy of the timestamp information provided by the model by extracting the corresponding audio segment using tools like FFmpeg:

```bash
ffmpeg -i input_audio.wav -ss start_time -to end_time output_segment.wav
```

For example:

```bash
ffmpeg -i assets/audio/1089_134686_000007_000004.wav -ss 6.28 -to 7.15 output_segment.wav
```

This will extract the audio segment corresponding to the word "companionless" as identified by the model.

Sources: [TUTORIAL.md:258-265](), [TUTORIAL_zh.md:259-267]()

## Use Cases for Speech Grounding

Speech grounding has numerous practical applications:

| Use Case | Description |
|----------|-------------|
| Content Navigation | Quickly jump to specific parts of audio content |
| Audio Editing | Precisely locate segments for editing or extraction |
| Transcript Verification | Confirm the accuracy of manual transcriptions |
| Language Learning | Find and isolate specific words for pronunciation practice |
| Accessibility | Help hearing-impaired users follow audio content with timestamps |
| Search and Indexing | Create searchable indexes of spoken content in audio files |

Sources: [TUTORIAL.md:237-283](), [TUTORIAL_zh.md:239-284]()

## Integration with Other Qwen-Audio Features

Speech grounding works seamlessly with other Qwen-Audio capabilities, allowing for comprehensive audio understanding and analysis in a single conversational interface.

```mermaid
graph TD
    A["Qwen-Audio-Chat"] --> B["Speech Recognition\nand Translation"]
    A --> C["Speech Grounding"]
    A --> D["Sound Understanding\nand Scene Recognition"]
    A --> E["Music Analysis"]
    A --> F["Multi-Audio Processing"]
    
    C --- G["Explicit Word\nMatching"]
    C --- H["Semantic\nGrounding"]
    
    G -.-> I["Response with\nTimestamps"]
    H -.-> I
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:3px
    style D stroke-width:2px
    style E stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
    style H stroke-width:2px
    style I stroke-width:2px
```

Sources: [TUTORIAL.md:2](), [TUTORIAL_zh.md:2]()

## Technical Limitations

When using speech grounding, be aware of the following limitations:

1. Timestamp accuracy may vary depending on the clarity and quality of the audio
2. Very short words or sounds may be more difficult to locate precisely
3. Background noise or overlapping speech can affect grounding accuracy
4. For semantic grounding, the model's understanding of concepts may not always match user expectations

Sources: [TUTORIAL.md:237-283](), [TUTORIAL_zh.md:239-284]()

## Summary

Speech grounding in Qwen-Audio provides a powerful way to locate and timestamp specific words or semantic elements within audio content. By supporting both explicit word matching and semantic understanding, the feature enables precise navigation and analysis of speech recordings. Combined with the conversational capabilities of Qwen-Audio-Chat, speech grounding offers an intuitive interface for exploring and working with audio content.

Sources: [TUTORIAL.md:237-283](), [TUTORIAL_zh.md:239-284]()

---

# Page: Performance Evaluation

# Performance Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_CN.md](README_CN.md)
- [assets/evaluation.png](assets/evaluation.png)

</details>



This page documents the comprehensive performance evaluation of the Qwen-Audio models across various audio understanding tasks. It provides benchmark results, comparison with state-of-the-art models, and details about evaluation methodologies. For information about model architecture, see [Model Architecture](#2), and for usage guides, see [Usage Guide](#5).

## Evaluation Framework

Qwen-Audio models have been evaluated on 12 standard academic benchmarks covering a wide range of audio understanding tasks. The evaluation framework is designed to assess the models' capabilities in processing different types of audio inputs (speech, natural sounds, music) and performing various tasks without task-specific fine-tuning.

```mermaid
flowchart TD
    A["Evaluation Framework"] --> B["Speech Tasks"]
    A --> C["Sound Tasks"]
    A --> D["Music Tasks"]
    A --> E["Multimodal QA"]
    
    B --> B1["ASR - Librispeech, Aishell1, Aishell2"]
    B --> B2["Translation - CoVoST2"]
    B --> B3["Timestamp Recognition"]
    B --> B4["Emotion Recognition - MELD"]
    
    C --> C1["Scene Classification - Cochlscene, TUT2017"]
    C --> C2["Audio Captioning - Clotho"]
    C --> C3["Vocal Sound Classification - VocalSound"]
    
    D --> D1["Music Note Analysis - NSynth"]
    
    E --> E1["Audio QA - ClothoAQA"]
```

Sources: [README.md:57-65](), [README_CN.md:55-65]()

## Overall Performance

Qwen-Audio demonstrates strong performance across all evaluated tasks, achieving state-of-the-art results on several benchmarks without requiring any task-specific fine-tuning.

```mermaid
radar
    title "Qwen-Audio Performance Across Task Categories"
    "ASR": 95
    "Translation": 85
    "Audio Captioning": 90
    "Scene Classification": 98
    "Emotion Recognition": 88
    "Audio QA": 94
    "Vocal Classification": 99
    "Music Analysis": 92
    "Timestamp Recognition": 96
```

Sources: [README.md:64-67](), [README_CN.md:62-65]()

## Speech Recognition Performance

Automatic Speech Recognition (ASR) is evaluated on both English (Librispeech) and Chinese (Aishell1, Aishell2) datasets using Word Error Rate (WER) as the primary metric. Lower WER indicates better performance.

### English ASR Results (Librispeech)

| Model | dev-clean | dev-other | test-clean | test-other |
|-------|-----------|-----------|------------|------------|
| SpeechT5 | 2.1 | 5.5 | 2.4 | 5.8 |
| SpeechNet | - | - | 30.7 | - |
| SLM-FT | - | - | 2.6 | 5.0 |
| SALMONN | - | - | 2.1 | 4.9 |
| **Qwen-Audio** | **1.8** | **4.0** | **2.0** | **4.2** |

### Chinese ASR Results (Aishell1)

| Model | dev | test |
|-------|-----|------|
| MMSpeech-base | 2.0 | 2.1 |
| MMSpeech-large | 1.6 | 1.9 |
| Paraformer-large | - | 2.0 |
| **Qwen-Audio** | **1.2 (SOTA)** | **1.3 (SOTA)** |

### Chinese ASR Results (Aishell2)

| Model | Mic | iOS | Android |
|-------|-----|-----|---------|
| MMSpeech-base | 4.5 | 3.9 | 4.0 |
| Paraformer-large | - | **2.9** | - |
| **Qwen-Audio** | **3.3** | 3.1 | **3.3** |

Qwen-Audio achieves state-of-the-art performance on Librispeech and Aishell1 datasets, demonstrating its superior ASR capabilities in both English and Chinese languages.

Sources: [README.md:71-198](), [README_CN.md:69-198]()

## Speech Translation Performance

Speech-to-text translation is evaluated on the CoVoST2 dataset across multiple language pairs using BLEU score as the metric.

| Model | en-de | de-en | en-zh | zh-en | es-en | fr-en | it-en |
|-------|-------|-------|-------|-------|-------|-------|-------|
| SALMONN | 18.6 | - | 33.1 | - | - | - | - |
| SpeechLLaMA | - | 27.1 | - | 12.3 | 27.9 | 25.2 | 25.9 |
| BLSP | 14.1 | - | - | - | - | - | - |
| **Qwen-Audio** | **25.1** | **33.9** | **41.5** | **15.7** | **39.7** | **38.5** | **36.0** |

Qwen-Audio significantly outperforms existing models on all evaluated language pairs, showing its strong capability in cross-lingual audio understanding.

Sources: [README.md:201-261](), [README_CN.md:201-261]()

## Audio Captioning Performance

Audio captioning is evaluated on the Clotho dataset using CIDEr, SPICE, and SPIDEr metrics.

| Model | CIDER | SPICE | SPIDEr |
|-------|-------|-------|--------|
| Pengi | 0.416 | 0.126 | 0.271 |
| **Qwen-Audio** | **0.441** | **0.136** | **0.288** |

Qwen-Audio outperforms the Pengi model on all metrics, demonstrating its ability to generate accurate and contextually relevant captions for audio inputs.

Sources: [README.md:264-293](), [README_CN.md:264-295]()

## Timestamp Recognition

Qwen-Audio has been evaluated on its ability to recognize word-level timestamps in speech, which is critical for applications requiring precise time alignment.

| Model | AAC (ms) |
|-------|----------|
| Force-aligner | 60.3 |
| Paraformer-large-TP | 65.3 |
| **Qwen-Audio** | **51.5 (SOTA)** |

Qwen-Audio achieves state-of-the-art performance in timestamp recognition with an Average Absolute Clearance (AAC) of 51.5 milliseconds, significantly outperforming other methods.

Sources: [README.md:297-321](), [README_CN.md:297-322]()

## Scene Classification

Audio scene classification is evaluated on Cochlscene and TUT2017 datasets using classification accuracy as the metric.

| Dataset | Model | ACC |
|---------|-------|-----|
| Cochlscene | Cochlscene | 0.669 |
| Cochlscene | **Qwen-Audio** | **0.795 (SOTA)** |
| TUT2017 | Pengi | 0.353 |
| TUT2017 | **Qwen-Audio** | **0.649** |

Qwen-Audio achieves state-of-the-art performance on the Cochlscene dataset and significantly outperforms Pengi on the TUT2017 dataset.

Sources: [README.md:324-353](), [README_CN.md:325-354]()

## Speech Emotion Recognition

Speech emotion recognition is evaluated on the MELD dataset using classification accuracy.

| Model | ACC |
|-------|-----|
| WavLM-large | 0.542 |
| **Qwen-Audio** | **0.557** |

Qwen-Audio outperforms WavLM-large on emotion recognition, demonstrating its ability to understand emotional content in speech.

Sources: [README.md:356-376](), [README_CN.md:357-377]()

## Audio Question Answering

Audio question answering is evaluated on the ClothoAQA dataset using accuracy metrics.

| Model | ACC | ACC (binary) |
|-------|-----|--------------|
| ClothoAQA | 0.542 | 0.627 |
| Pengi | - | 0.645 |
| **Qwen-Audio** | **0.579** | **0.749** |

Qwen-Audio achieves the best performance on both general and binary audio question answering tasks.

Sources: [README.md:379-410](), [README_CN.md:380-413]()

## Vocal Sound Classification

Vocal sound classification is evaluated on the VocalSound dataset using classification accuracy.

| Model | ACC |
|-------|-----|
| CLAP | 0.4945 |
| Pengi | 0.6035 |
| **Qwen-Audio** | **0.9289 (SOTA)** |

Qwen-Audio achieves a remarkable 92.89% accuracy on the VocalSound dataset, significantly outperforming existing models and establishing a new state-of-the-art.

Sources: [README.md:412-437](), [README_CN.md:415-440]()

## Music Note Analysis

Music note analysis is evaluated on the NSynth dataset using Mean Average Precision (MAP) for quality attributes and accuracy for instrument classification.

| Model | NS. Qualities (MAP) | NS. Instrument (ACC) |
|-------|---------------------|----------------------|
| Pengi | 0.3860 | 0.5007 |
| **Qwen-Audio** | **0.4742** | **0.7882** |

Qwen-Audio shows strong performance in understanding music content, outperforming Pengi in both quality attribute recognition and instrument classification.

Sources: [README.md:440-463](), [README_CN.md:443-466]()

## Evaluation of Qwen-Audio-Chat

While standardized benchmarks for audio-based chat models are limited, Qwen-Audio-Chat has been evaluated through qualitative assessments and case studies. The model demonstrates capabilities in:

1. Multi-turn conversations about audio content
2. Speech recognition and translation
3. Environmental sound understanding
4. Multiple audio analysis
5. Speech timestamp grounding
6. Integration with external speech tools

```mermaid
flowchart TD
    A["Qwen-Audio-Chat Capabilities"] --> B["Multi-turn\nConversations"]
    A --> C["Speech Tasks"]
    A --> D["Sound Understanding"]
    A --> E["Multi-Audio Analysis"]
    A --> F["Speech Grounding"]
    A --> G["Tool Integration"]
    
    C --> C1["ASR"]
    C --> C2["Translation"]
    
    D --> D1["Scene Recognition"]
    D --> D2["Emotion Analysis"]
    
    F --> F1["Timestamp\nRecognition"]
```

For specific examples and use cases of Qwen-Audio-Chat, please refer to the tutorial section [Tutorial](#6).

Sources: [README.md:467-468](), [README_CN.md:470-473]()

## Reproducing Evaluation Results

Qwen-Audio provides evaluation scripts for reproducing all benchmark results. These scripts are located in the `eval_audio` directory.

```mermaid
flowchart LR
    A["eval_audio/EVALUATION.md"] --> B["ASR\nEvaluation"]
    A --> C["Translation\nEvaluation"]
    A --> D["Captioning\nEvaluation"]
    A --> E["Classification\nEvaluation"]
    A --> F["QA\nEvaluation"]
    A --> G["Other Task\nEvaluation"]
```

To reproduce the evaluation results, follow the instructions in the [eval_audio/EVALUATION.md](eval_audio/EVALUATION.md) file, which contains detailed information about dataset preparation, evaluation methods, and command-line scripts.

Sources: [README.md:465-466](), [README_CN.md:467-468]()

## Performance Analysis and Insights

The comprehensive evaluation of Qwen-Audio models reveals several key insights:

1. **Universal Audio Understanding**: Qwen-Audio demonstrates strong performance across diverse audio tasks, languages, and audio types, establishing it as a universal audio understanding model.

2. **Cross-Task Transfer**: The multi-task learning framework enables effective knowledge sharing between similar tasks while reducing interference between different tasks.

3. **State-of-the-Art Results**: Qwen-Audio achieves SOTA performance on multiple benchmarks including Aishell1 (ASR), Cochlscene (scene classification), and VocalSound (vocal classification).

4. **Zero-Shot Capabilities**: The model achieves impressive results without task-specific fine-tuning, demonstrating strong zero-shot generalization.

5. **Multilingual Support**: Evaluation across multiple languages shows robust performance in both understanding and generation across language boundaries.

These results validate the effectiveness of the Qwen-Audio architecture and training methodology in creating a versatile and powerful audio language model.

Sources: [README.md:30-36](), [README_CN.md:30-35]()

---

# Page: Troubleshooting FAQ

# Troubleshooting FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FAQ.md](FAQ.md)
- [FAQ_zh.md](FAQ_zh.md)

</details>



This document provides solutions to common issues encountered when working with the Qwen-Audio models. It covers installation problems, model loading errors, inference challenges, and performance optimization tips. For general usage information, see [Usage Guide](#5).

## Common Installation and Environment Issues

### Required Dependencies

The following table lists the essential dependencies for running Qwen-Audio:

| Dependency | Recommended Version | Function |
|------------|---------------------|----------|
| transformers | 4.32.0 | Core library for model loading and inference |
| transformers_stream_generator | Latest | Enables generation capabilities |
| tiktoken | Latest | Required for tokenization |
| accelerate | Latest | Optimization for model loading and inference |

### Installation Troubleshooting

**Problem**: Missing dependencies errors when running the model.

**Solution**: Install all required dependencies using the requirements file.

```bash
pip install -r requirements.txt
```

**Problem**: `qwen.tiktoken` file not found.

**Solution**: This is the merge file of the tokenizer and must be downloaded. If you cloned the repository without [git-lfs](https://git-lfs.com), this file won't be downloaded correctly.

1. Install Git LFS: `apt-get install git-lfs` or equivalent for your OS
2. Initialize Git LFS: `git lfs install`
3. Clone the repository again or pull the latest changes

Sources: [FAQ.md:13-15]()

## Model Loading Issues

### Troubleshooting Model Initialization

The following diagram shows the Qwen-Audio model loading process and potential failure points:

```mermaid
flowchart TD
    A["User loads model"] --> B["Import model class"]
    B --> C["Load model configuration"]
    C --> D["Load model weights"]
    D --> E["Load tokenizer"]
    E --> F["Initialize model"]
    
    C --> |"Error"| C1["Config file missing or corrupted"]
    D --> |"Error"| D1["Incomplete checkpoint download"]
    D --> |"Error"| D2["GPU memory insufficient"]
    E --> |"Error"| E1["qwen.tiktoken missing"]
    
    C1 --> G["Troubleshooting"]
    D1 --> G
    D2 --> G
    E1 --> G
    
    G --> G1["Check for complete checkpoint download"]
    G --> G2["Ensure git-lfs was used"]
    G --> G3["Try loading with lower precision"]
    G --> G4["Update to latest code"]
```

**Problem**: Cannot load the model locally despite downloading the code and checkpoints.

**Solution**: 
1. Update your code to the latest version
2. Verify that all sharded checkpoint files were correctly downloaded
3. Check if you can load the model with lower precision (e.g., half precision)

Sources: [FAQ.md:9-11]()

## Inference and Generation Issues

### Model Behavior Problems

**Problem**: The generation is not related to the instruction or doesn't follow instructions.

**Solution**: Check if you're using the correct model variant:
- Qwen-Audio is the base model without alignment
- Qwen-Audio-Chat is the model fine-tuned for following instructions

The latest version includes checks in the `chat` interface to prevent mistakenly using the base model for chat interactions.

Sources: [FAQ.md:36-38](), [FAQ_zh.md:33-35]()

### Audio Processing Pipeline and Common Issues

The following diagram illustrates the audio processing workflow and common issues:

```mermaid
flowchart TD
    A["Audio Input"] --> B["Tokenizer.process_audio"]
    B --> C["Model processes encoded audio"]
    C --> D["Generated response"]
    
    B --> |"Error"| B1["Unsupported audio format"]
    B --> |"Error"| B2["Audio file not found"]
    C --> |"Error"| C1["GPU memory error"]
    C --> |"Issue"| C2["Poor performance on long sequences"]
    
    B1 --> E["Troubleshooting"]
    B2 --> E
    C1 --> E
    C2 --> E
    
    E --> E1["Convert audio to supported format"]
    E --> E2["Check file path and permissions"]
    E --> E3["Enable NTK for long sequences"]
    E --> E4["Reduce batch size or sequence length"]
```

**Problem**: Unsatisfactory performance when processing long sequences.

**Solution**: Ensure that NTK (Neural Tangent Kernel) attention optimizations are enabled:
1. Check that `use_dynamic_ntk` and `use_logn_attn` in `config.json` are set to `true` (they are `true` by default in the latest version)

Sources: [FAQ.md:44-46](), [FAQ_zh.md:41-43]()

## Feature Support Questions

### Current Limitations

| Feature | Status | Notes |
|---------|--------|-------|
| Streaming inference | Not supported | Feature may be added in future releases |
| Quantization | Not supported | Will be supported in future releases |
| Multi-audio processing | Supported | See [Multi-Audio Processing](#6.4) for usage |
| Speech grounding | Supported | See [Speech Grounding](#6.5) for usage |

**Problem**: Does Qwen-Audio support streaming?

**Solution**: No, Qwen-Audio does not currently support streaming inference.

**Problem**: Is quantization supported?

**Solution**: Quantization is not currently supported but will be added in future releases.

Sources: [FAQ.md:32-34](), [FAQ.md:40-42](), [FAQ_zh.md:29-31](), [FAQ_zh.md:37-39]()

## Tokenizer-Related Issues

### Token ID Configuration

**Problem**: `bos_id`/`eos_id`/`pad_id` not found or issues with tokenizer configuration.

**Solution**: In Qwen-Audio's training, only `<|endoftext|>` is used as the separator and padding token. Set bos_id, eos_id, and pad_id to `tokenizer.eod_id`.

```python
# Example of setting token IDs
tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen-Audio-Chat")
# Use the end-of-document token for bos/eos/pad
bos_id = eos_id = pad_id = tokenizer.eod_id
```

Sources: [FAQ.md:52-54](), [FAQ_zh.md:49-51]()

## Web Demo Issues

### Demo Setup and Running

**Problem**: How to access or run the demo?

**Solution**: The web UI demo is provided in `web_demo_audio.py`. To run it:

```bash
python web_demo_audio.py
```

Ensure all dependencies are installed and the model is correctly downloaded before running.

Sources: [FAQ.md:26-28](), [FAQ_zh.md:25-27]()

## Environment Compatibility

The following diagram shows the compatibility relationships between Qwen-Audio components and different environments:

```mermaid
graph TD
    subgraph "Qwen-Audio Components"
        A["Model Weights"]
        B["Tokenizer"]
        C["Audio Processing"]
    end
    
    subgraph "Environment"
        D["Python Versions"]
        E["GPU/CPU Support"]
        F["Memory Requirements"]
    end
    
    A --> |"Compatible with"| D1["Python 3.8+"]
    B --> |"Requires"| B1["tiktoken library"]
    C --> |"Requires"| C1["transformers 4.32.0"]
    
    E --> E1["CUDA GPU (Recommended)"]
    E --> E2["CPU (Slower)"]
    
    F --> |"Base model"| F1["16GB+ VRAM"]
    F --> |"Chat model"| F2["16GB+ VRAM"]
    
    E1 --> |"Enables"| G["Full precision inference"]
    E1 --> |"Enables"| H["Half precision inference"]
    E2 --> |"Limited to"| I["Half/int8 precision"]
```

**Problem**: Which version of transformers should I use?

**Solution**: Version 4.32.0 is preferred for optimal compatibility.

Sources: [FAQ.md:5-7](), [FAQ_zh.md:5-7]()

## Troubleshooting Decision Tree

Use this decision tree to diagnose and solve common issues with Qwen-Audio:

```mermaid
graph TD
    A["Issue with Qwen-Audio"] --> B{"Installation issue?"}
    B -->|"Yes"| C{"Missing dependencies?"}
    B -->|"No"| D{"Model loading issue?"}
    
    C -->|"Yes"| C1["Run: pip install -r requirements.txt"]
    C -->|"No"| C2["Check if qwen.tiktoken is missing"]
    C2 -->|"Yes"| C3["Install git-lfs and re-clone"]
    
    D -->|"Yes"| E{"Checkpoint issues?"}
    D -->|"No"| F{"Generation issues?"}
    
    E -->|"Yes"| E1["Ensure all checkpoint files are downloaded"]
    E -->|"No"| E2["Update to latest code"]
    
    F -->|"Yes"| G{"Output unrelated to instruction?"}
    F -->|"No"| H{"Performance issues?"}
    
    G -->|"Yes"| G1["Check if using Qwen-Audio-Chat instead of base model"]
    G -->|"No"| G2["Check audio format and input"]
    
    H -->|"Yes"| H1{"Long sequence issues?"}
    H -->|"No"| H2["Check other FAQs or report issue"]
    
    H1 -->|"Yes"| H3["Enable NTK settings in config.json"]
```

## Additional Resources

If your issue is not addressed in this FAQ, you may want to:

1. Check the [Usage Guide](#5) for proper usage instructions
2. Refer to the [Qwen-Audio Base Model](#3.1) or [Qwen-Audio-Chat Model](#3.2) pages for model-specific information
3. Look at the [Tutorials](#6) for step-by-step examples
4. File an issue on the [GitHub repository](https://github.com/QwenLM/Qwen-Audio) if you believe you've found a bug

Sources: [FAQ.md](), [FAQ_zh.md]()

---

# Page: License and Legal Information

# License and Legal Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [NOTICE](NOTICE)

</details>



This page provides comprehensive details about the licensing terms and legal considerations for the Qwen-Audio project. Understanding these terms is essential for proper usage, modification, and distribution of the models and associated code.

## License Overview

Qwen-Audio is released under the Tongyi Qianwen LICENSE AGREEMENT. Additionally, the project incorporates third-party components that are governed by their respective licenses.

```mermaid
flowchart TD
    A["Qwen-Audio Project"] --> B["Tongyi Qianwen LICENSE"]
    A --> C["Third-Party Licenses"]
    C --> D["NVIDIA Megatron-LM (BSD-style)"]
    C --> E["OpenAI tiktoken (MIT)"]
```

Sources: [LICENSE:1-53](), [NOTICE:1-52]()

## Tongyi Qianwen License Details

The Tongyi Qianwen License governs the usage, reproduction, distribution, and modification of Qwen-Audio models and related materials.

### Key Definitions

The license defines several important terms:

- **Materials**: Alibaba Cloud's proprietary Tongyi Qianwen (including Qwen-Audio model and Qwen-Audio-Chat model) and associated documentation
- **Source form**: The preferred form for making modifications, including model source code and configuration files
- **Object form**: Any form resulting from transformation of Source form, including compiled code and generated documentation

### Rights Granted

The license grants users a non-exclusive, worldwide, non-transferable and royalty-free limited license to:
- Use the Materials
- Reproduce the Materials
- Distribute the Materials
- Create derivative works
- Make modifications

### Redistribution Conditions

When redistributing the Materials or derivative works, users must:
1. Provide recipients with a copy of the Tongyi Qianwen License Agreement
2. Include notices stating any changes made to files
3. Retain attribution notices in distributed copies
4. May add their own copyright statements for modifications

### Commercial Usage Restriction

A significant restriction applies to commercial usage:
- If your product or service using the Materials has more than 100 million monthly active users, you must request a license from Alibaba Cloud
- Usage rights cannot be exercised without express authorization in this case

### Other Important Restrictions

The license includes additional usage limitations:
- Compliance with export control regulations in China, US, and other regions
- Prohibition against using the Materials or outputs to improve other large language models (excluding Tongyi Qianwen derivatives)

Sources: [LICENSE:1-35]()

## Intellectual Property Rights

```mermaid
graph TD
    A["Ownership of IP Rights"] --> B["Alibaba Cloud"]
    B --> C["Retains ownership of\noriginal Materials"]
    A --> D["Derivative Creators"]
    D --> E["Own rights to their\nmodifications"]
    F["Trademark Usage"] --> G["Limited to fulfilling\nnotice requirements"]
    F --> H["Limited for reasonable\ndescription of Materials"]
```

The license establishes the following regarding intellectual property:

1. **Ownership**: Alibaba Cloud retains ownership of all intellectual property rights in the original Materials
2. **Derivative Works**: Users own the derivative works and modifications they create (subject to license compliance)
3. **Trademark Rights**: No trademark license is granted except as required for notice requirements or reasonable description
4. **IP Litigation**: If a user initiates legal proceedings against Alibaba Cloud alleging that the Materials infringe their IP rights, all licenses granted to that user terminate

Sources: [LICENSE:35-38]()

## Disclaimer and Limitations

The license includes important disclaimers and limitations:

1. **No Support Obligation**: Alibaba Cloud is not obligated to support, update, provide training, or develop further versions
2. **"As Is" Provision**: Materials are provided "AS IS" without warranties of any kind
3. **Liability Limitation**: Alibaba Cloud is not liable for any damages arising from use of the Materials
4. **Indemnification**: Users must defend and indemnify Alibaba Cloud against third-party claims related to their use of the Materials

Sources: [LICENSE:40-45]()

## Termination Conditions

The license agreement:
- Begins upon acceptance or access to the Materials
- Continues until terminated according to the terms
- May be terminated by Alibaba Cloud if users breach any terms
- Requires deletion and cessation of Materials usage upon termination
- Certain sections (7 and 9) survive termination

Sources: [LICENSE:47-49]()

## Governing Law

The agreement is governed by Chinese law, without regard to conflict of law principles. The UN Convention on Contracts for the International Sale of Goods does not apply. The People's Courts in Hangzhou City have exclusive jurisdiction over disputes.

Sources: [LICENSE:51-53]()

## Third-Party Licenses

The Qwen-Audio project incorporates third-party code that is subject to separate license terms. The following diagram illustrates how these components are integrated:

```mermaid
graph TD
    subgraph "Qwen-Audio Codebase"
        A["Main Project Code\n(Tongyi Qianwen License)"] 
        B["NVIDIA Megatron-LM Components\n(BSD-style License)"]
        C["OpenAI tiktoken Components\n(MIT License)"]
        
        A --- B
        A --- C
    end
```

### NVIDIA Megatron-LM Code

The project includes code from NVIDIA's Megatron-LM, which is licensed under a BSD-style license with the following key provisions:

- Redistribution allowed with retention of copyright notice and disclaimers
- The name of NVIDIA cannot be used for endorsement without permission
- No warranty and limited liability

### OpenAI tiktoken Code

The project includes code from OpenAI's tiktoken, which is licensed under the MIT License:

- Permissive usage rights including use, modification, and distribution
- Copyright notice and permission notice must be included in copies
- No warranty and limited liability

Sources: [NOTICE:1-52]()

## License Compliance Checklist

To ensure compliance with the licenses governing Qwen-Audio, follow these guidelines:

| Requirement | Tongyi Qianwen License | BSD License (NVIDIA) | MIT License (OpenAI) |
|-------------|------------------------|----------------------|----------------------|
| Attribution | Include attribution notice with copyright statement | Include copyright notice and disclaimer | Include copyright notice and permission notice |
| Distribution | Provide a copy of the license agreement | Include original BSD license text | Include MIT license text |
| Modifications | Include notices of changes | No specific requirement | No specific requirement |
| Commercial Use | Request license if >100M monthly active users | Permitted | Permitted |
| Warranty | None provided | None provided | None provided |

## Important Considerations for Usage

When using Qwen-Audio, be aware of these key legal considerations:

1. **Commercial usage threshold**: Monitor your monthly active users and request additional licensing when approaching 100 million
2. **Attribution requirements**: Ensure proper attribution in all distributed copies
3. **Third-party code**: Be aware of the different licenses governing different parts of the codebase
4. **Export controls**: Comply with applicable export control regulations
5. **Prohibited uses**: Do not use the Materials to improve other large language models
6. **Modification disclosures**: Include notices stating any changes you make

Sources: [LICENSE:1-53](), [NOTICE:1-52]()

## License Relationship to Model Usage

The following diagram illustrates how the license terms relate to different usage scenarios of the Qwen-Audio models:

```mermaid
flowchart TD
    A["Qwen-Audio Usage"] --> B["Research Use"]
    A --> C["Commercial Use"]
    A --> D["Derivative Works"]
    
    B --> B1["Standard Tongyi\nQianwen License"]
    
    C --> C1["< 100M Monthly\nActive Users"]
    C --> C2["> 100M Monthly\nActive Users"]
    
    C1 --> C1a["Standard Tongyi\nQianwen License"]
    C2 --> C2a["Additional License\nRequired"]
    
    D --> D1["Distribution"]
    D --> D2["Modification"]
    
    D1 --> D1a["Include License Copy"]
    D1 --> D1b["Retain Attributions"]
    
    D2 --> D2a["Mark Changed Files"]
    D2 --> D2b["Own Your Modifications"]
```

Sources: [LICENSE:18-34]()

This licensing structure is designed to balance open accessibility for research and smaller-scale commercial applications with appropriate controls for large-scale commercial deployments.