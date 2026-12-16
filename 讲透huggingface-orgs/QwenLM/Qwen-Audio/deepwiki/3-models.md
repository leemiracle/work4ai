<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/Qwen-Audio · page 3 Models · fetched 2026-11-18 -->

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

