<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 2 Model Architecture · fetched 2026-11-18 -->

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

